"""FR-9 – FR-11, AD-3, AD-6: TestmodusKlient gir de lagrede svarene for eksempelparene.

Svarfilene lages av fiksturen `eksempler` i en midlertidig mappe. Ingen test
bruker de ekte lagrede svarene (AD-17).
"""

import inspect

import pytest

from ki.modeller import Brev, CVForbedringer, Forklaring, GapAnalyse, Innstillinger
from ki.port import IkkeITestmodus, KIKlient, KIUgyldigSvar
from ki.testmodus_klient import TestmodusKlient
from ki.tests.conftest import ANNONSE, CV
from nokkelord.modeller import Nokkelordresultat

GAP = {
    "krav": [
        {"krav": "Python", "status": "matcher", "begrunnelse": "Står under ferdigheter."},
        {"krav": "SQL", "status": "mangler", "begrunnelse": "Nevnes ikke i CV-en."},
    ]
}
INNSTILLINGER = Innstillinger(
    sprak="nb", tone="formell", svarform="fullt_utkast", onskede_nokkelord=["Git"]
)


RESULTAT = Nokkelordresultat(funnet=["python"], mangler=["sql"], andel=0.5)


@pytest.mark.parametrize("par", ["A", "B", "C"])
def test_gap_analyse_gir_det_lagrede_svaret_for_a_b_og_c(eksempler, par):
    eksempler.skriv_svar(par, "gap_analyse", GAP, sprak="nb")

    svar = TestmodusKlient().gap_analyse(CV[par], ANNONSE[par], "nb")

    assert svar == GapAnalyse.model_validate(GAP)
    assert [krav.status for krav in svar.krav] == ["matcher", "mangler"]


def test_teksten_gir_treff_ogsa_med_crlf(eksempler):
    eksempler.skriv_svar("A", "gap_analyse", GAP, sprak="en")

    svar = TestmodusKlient().gap_analyse(
        CV["A"].replace("\n", "\r\n"), ANNONSE["A"].replace("\n", "\r\n"), "en"
    )

    assert svar == GapAnalyse.model_validate(GAP)


def test_alle_fire_operasjonene_gir_validerte_svar(eksempler):
    eksempler.skriv_svar("A", "brev", {"avsnitt": ["Hei."], "punkter": []}, sprak="nb", tone="formell", svarform="fullt_utkast")
    eksempler.skriv_svar("A", "cv_forbedring", {"forslag": [{"del_av_cv": "Ferdigheter", "forslag": "Nevn SQL."}]}, sprak="nb")
    eksempler.skriv_svar("A", "nokkelord_forklaring", {"forklaring": "Bra.", "omformuleringer": []}, sprak="nb")
    klient = TestmodusKlient()

    assert klient.brev(CV["A"], ANNONSE["A"], INNSTILLINGER, ["SQL"]) == Brev(avsnitt=["Hei."], punkter=[])
    assert isinstance(klient.cv_forbedring(CV["A"], ANNONSE["A"], "nb", ["SQL"]), CVForbedringer)
    assert isinstance(
        klient.nokkelord_forklaring(CV["A"], ANNONSE["A"], "nb", RESULTAT), Forklaring
    )


def test_brev_velger_fil_etter_tone_og_svarform(eksempler):
    eksempler.skriv_svar("B", "brev", {"avsnitt": ["Formelt."], "punkter": []}, sprak="nb", tone="formell", svarform="fullt_utkast")
    eksempler.skriv_svar("B", "brev", {"avsnitt": [], "punkter": ["Uformelt."]}, sprak="nb", tone="uformell", svarform="kun_forslag")
    uformell = INNSTILLINGER.model_copy(update={"tone": "uformell", "svarform": "kun_forslag"})

    svar = TestmodusKlient().brev(CV["B"], ANNONSE["B"], uformell, [])

    assert svar.punkter == ["Uformelt."]


def test_endret_cv_gir_ikke_i_testmodus(eksempler):
    eksempler.skriv_svar("A", "gap_analyse", GAP, sprak="nb")

    with pytest.raises(IkkeITestmodus):
        TestmodusKlient().gap_analyse(CV["A"] + "\nSertifikat klasse B", ANNONSE["A"], "nb")


def test_annen_annonse_gir_ikke_i_testmodus(eksempler):
    eksempler.skriv_svar("A", "gap_analyse", GAP, sprak="nb")

    with pytest.raises(IkkeITestmodus):
        TestmodusKlient().gap_analyse(CV["A"], ANNONSE["B"], "nb")


def test_manglende_svarfil_gir_ikke_i_testmodus(eksempler):
    eksempler.skriv_svar("A", "gap_analyse", GAP, sprak="nb")

    with pytest.raises(IkkeITestmodus):
        TestmodusKlient().gap_analyse(CV["A"], ANNONSE["A"], "en")


@pytest.mark.parametrize(
    "innhold",
    [
        "ikke json",
        '["svar"]',
        '{"meta": {}}',
        '{"meta": {}, "svar": {"krav": [{"krav": "Python", "status": "kanskje", "begrunnelse": ""}]}}',
    ],
)
def test_odelagt_svarfil_gir_ki_ugyldig_svar_uten_cv_teksten(eksempler, innhold):
    fil = eksempler.skriv_svar("A", "gap_analyse", GAP, sprak="nb")
    fil.write_text(innhold, encoding="utf-8")

    with pytest.raises(KIUgyldigSvar) as feil:
        TestmodusKlient().gap_analyse(CV["A"], ANNONSE["A"], "nb")

    assert "Ola Testmann" not in str(feil.value)


def test_testmodus_klient_er_en_kiklient():
    assert isinstance(TestmodusKlient(), KIKlient)


@pytest.mark.parametrize(
    "operasjon", ["gap_analyse", "brev", "cv_forbedring", "nokkelord_forklaring"]
)
def test_testmodus_klient_har_de_samme_signaturene_som_kiklient(operasjon):
    assert list(inspect.signature(getattr(TestmodusKlient, operasjon)).parameters) == list(
        inspect.signature(getattr(KIKlient, operasjon)).parameters
    )

"""FR-6, FR-7, FR-9 – FR-11, AD-3, AD-6, AD-8: TestmodusKlient gir de lagrede svarene for eksempelparene.

Svarfilene lages av fiksturen `eksempler` i en midlertidig mappe. Ingen test
bruker de ekte lagrede svarene (AD-17).
"""

import inspect
import itertools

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
    eksempler.skriv_svar("A", "brev", {"svarform": "fullt_utkast", "avsnitt": ["Hei."], "punkter": []}, sprak="nb", tone="formell", svarform="fullt_utkast")
    eksempler.skriv_svar("A", "cv_forbedring", {"forslag": [{"del_av_cv": "Ferdigheter", "forslag": "Nevn SQL."}]}, sprak="nb")
    eksempler.skriv_svar("A", "nokkelord_forklaring", {"forklaring": "Bra.", "omformuleringer": []}, sprak="nb")
    klient = TestmodusKlient()

    assert klient.brev(CV["A"], ANNONSE["A"], INNSTILLINGER, ["SQL"]) == Brev(svarform="fullt_utkast", avsnitt=["Hei."], punkter=[])
    assert isinstance(klient.cv_forbedring(CV["A"], ANNONSE["A"], "nb", ["SQL"]), CVForbedringer)
    assert isinstance(
        klient.nokkelord_forklaring(CV["A"], ANNONSE["A"], "nb", RESULTAT), Forklaring
    )


def test_brev_velger_fil_etter_tone_og_svarform(eksempler):
    eksempler.skriv_svar("B", "brev", {"svarform": "fullt_utkast", "avsnitt": ["Formelt."], "punkter": []}, sprak="nb", tone="formell", svarform="fullt_utkast")
    eksempler.skriv_svar("B", "brev", {"svarform": "kun_forslag", "avsnitt": [], "punkter": ["Uformelt."]}, sprak="nb", tone="uformell", svarform="kun_forslag")
    uformell = INNSTILLINGER.model_copy(update={"tone": "uformell", "svarform": "kun_forslag"})

    svar = TestmodusKlient().brev(CV["B"], ANNONSE["B"], uformell, [])

    assert svar.punkter == ["Uformelt."]


def lagret_brev(par: str, sprak: str, tone: str, svarform: str) -> dict:
    """Et lagret brev som `model_dump` av `Brev`, med innstillingene i teksten (AD-6)."""
    tekst = f"{par} {sprak} {tone} {svarform}"
    if svarform == "fullt_utkast":
        return {"svarform": svarform, "avsnitt": [tekst], "punkter": []}
    return {"svarform": svarform, "avsnitt": [], "punkter": [tekst]}


KOMBINASJONER = list(
    itertools.product(["nb", "en"], ["formell", "uformell"], ["fullt_utkast", "kun_forslag"])
)


@pytest.mark.parametrize(("sprak", "tone", "svarform"), KOMBINASJONER)
@pytest.mark.parametrize("par", ["A", "B", "C"])
def test_brev_gir_riktig_lagret_brev_for_alle_atte_kombinasjonene(eksempler, par, sprak, tone, svarform):
    # Alle åtte filene finnes, så testen viser at klienten velger riktig fil.
    for s, t, f in KOMBINASJONER:
        eksempler.skriv_svar(par, "brev", lagret_brev(par, s, t, f), sprak=s, tone=t, svarform=f)
    innstillinger = Innstillinger(sprak=sprak, tone=tone, svarform=svarform, onskede_nokkelord=[])

    brev = TestmodusKlient().brev(CV[par], ANNONSE[par], innstillinger, ["SQL"])

    assert brev == Brev.model_validate(lagret_brev(par, sprak, tone, svarform))
    assert brev.svarform == svarform


def test_lagret_brev_med_annen_svarform_gir_ki_ugyldig_svar(eksempler):
    # Fila for fullt utkast inneholder et brev med kun forslag.
    eksempler.skriv_svar(
        "A", "brev", lagret_brev("A", "nb", "formell", "kun_forslag"), sprak="nb", tone="formell", svarform="fullt_utkast"
    )

    with pytest.raises(KIUgyldigSvar) as feil:
        TestmodusKlient().brev(CV["A"], ANNONSE["A"], INNSTILLINGER, [])

    assert "Ola Testmann" not in str(feil.value)


def test_lagret_brev_uten_svarform_gir_ki_ugyldig_svar(eksempler):
    eksempler.skriv_svar(
        "A", "brev", {"avsnitt": ["Hei."], "punkter": []}, sprak="nb", tone="formell", svarform="fullt_utkast"
    )

    with pytest.raises(KIUgyldigSvar):
        TestmodusKlient().brev(CV["A"], ANNONSE["A"], INNSTILLINGER, [])


def test_brev_for_egen_cv_gir_ikke_i_testmodus(eksempler):
    eksempler.skriv_svar(
        "A", "brev", lagret_brev("A", "nb", "formell", "fullt_utkast"), sprak="nb", tone="formell", svarform="fullt_utkast"
    )

    with pytest.raises(IkkeITestmodus):
        TestmodusKlient().brev("Min egen CV\n\nFerdigheter: Rust", ANNONSE["A"], INNSTILLINGER, [])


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

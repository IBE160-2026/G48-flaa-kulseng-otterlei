"""AD-3, AD-8, AD-16: typene og feilene i KI-grensesnittet.

Feltnavnene er de promptene i ki/prompter/ forutsetter (ki/prompter/README.md).
"""

import inspect
from typing import get_args

import pytest
from pydantic import ValidationError

from ki import port
from ki.modeller import (
    Brev,
    BrevTekst,
    CVForbedringer,
    CVForslag,
    Forklaring,
    GapAnalyse,
    Innstillinger,
    Krav,
    Omformulering,
)
from kjerne.valg import Sprak, Svarform, Tone


def test_valgene_har_de_samme_verdiene_som_innstillinger():
    felt = Innstillinger.model_fields
    assert set(get_args(felt["sprak"].annotation)) == set(Sprak.values)
    assert set(get_args(felt["tone"].annotation)) == set(Tone.values)
    assert set(get_args(felt["svarform"].annotation)) == set(Svarform.values)


def test_innstillinger_godtar_bare_kjente_verdier():
    Innstillinger(sprak="nb", tone="formell", svarform="kun_forslag", onskede_nokkelord=["SQL"])
    with pytest.raises(ValidationError):
        Innstillinger(sprak="sv", tone="formell", svarform="kun_forslag", onskede_nokkelord=[])


def test_feltnavnene_promptene_forutsetter():
    assert set(Krav.model_fields) == {"krav", "status", "begrunnelse"}
    assert set(get_args(Krav.model_fields["status"].annotation)) == {"matcher", "mangler"}
    assert set(GapAnalyse.model_fields) == {"krav"}
    assert set(Brev.model_fields) == {"svarform", "avsnitt", "punkter"}
    assert set(BrevTekst.model_fields) == {"avsnitt", "punkter"}
    assert set(CVForslag.model_fields) == {"del_av_cv", "forslag"}
    assert set(CVForbedringer.model_fields) == {"forslag"}
    assert set(Omformulering.model_fields) == {"nokkelord", "forslag"}
    assert set(Forklaring.model_fields) == {"forklaring", "omformuleringer"}


def test_brev_har_de_samme_svarformene_som_innstillinger():
    assert set(get_args(Brev.model_fields["svarform"].annotation)) == set(Svarform.values)


def test_fullt_utkast_har_avsnitt_og_ingen_punkter():
    brev = Brev(svarform="fullt_utkast", avsnitt=["Hei,", "Med vennlig hilsen"], punkter=[])
    assert brev.avsnitt == ["Hei,", "Med vennlig hilsen"]


def test_kun_forslag_har_punkter_og_ingen_avsnitt():
    brev = Brev(svarform="kun_forslag", avsnitt=[], punkter=["Skriv om Python-prosjektet."])
    assert brev.punkter == ["Skriv om Python-prosjektet."]


@pytest.mark.parametrize("svarform", ["fullt_utkast", "kun_forslag"])
@pytest.mark.parametrize(
    ("avsnitt", "punkter"),
    [(["Avsnitt."], ["Punkt."]), ([], [])],
    ids=["begge-fylt", "begge-tomme"],
)
def test_brev_med_begge_feltene_fylt_eller_tomme_avvises(svarform, avsnitt, punkter):
    with pytest.raises(ValidationError):
        Brev(svarform=svarform, avsnitt=avsnitt, punkter=punkter)


@pytest.mark.parametrize(
    ("svarform", "avsnitt", "punkter"),
    [("fullt_utkast", [], ["Punkt."]), ("kun_forslag", ["Avsnitt."], [])],
)
def test_brev_med_feil_felt_for_svarformen_avvises(svarform, avsnitt, punkter):
    with pytest.raises(ValidationError):
        Brev(svarform=svarform, avsnitt=avsnitt, punkter=punkter)


@pytest.mark.parametrize(
    ("svarform", "avsnitt", "punkter"),
    [
        ("fullt_utkast", ["  "], []),
        ("fullt_utkast", ["Hei,", ""], []),
        ("fullt_utkast", ["Hei,", " \n\t"], []),
        ("kun_forslag", [], ["   "]),
        ("kun_forslag", [], ["Nevn sommerjobben.", ""]),
    ],
    ids=["bare-mellomrom", "tomt-avsnitt", "linjeskift-og-tab", "tomt-punkt", "ett-tomt-punkt"],
)
def test_brev_med_tomme_avsnitt_eller_punkter_avvises(svarform, avsnitt, punkter):
    """Issue #108: et brev med tomme avsnitt eller punkter skal stoppes her, ikke i steg 4."""
    with pytest.raises(ValidationError):
        Brev(svarform=svarform, avsnitt=avsnitt, punkter=punkter)


def test_brev_uten_svarform_avvises():
    with pytest.raises(ValidationError):
        Brev.model_validate({"avsnitt": ["Hei."], "punkter": []})


def test_brevet_kan_lagres_som_json_og_leses_igjen():
    brev = Brev(svarform="kun_forslag", avsnitt=[], punkter=["Nevn sommerjobben."])
    assert Brev.model_validate(brev.model_dump(mode="json")) == brev


def test_svarene_kan_lagres_som_json_og_leses_igjen():
    # Tjenestene lagrer med model_dump(mode="json") og leser med model_validate() (AD-9).
    gap = GapAnalyse(krav=[Krav(krav="SQL", status="mangler", begrunnelse="Står ikke i CV-en.")])
    assert GapAnalyse.model_validate(gap.model_dump(mode="json")) == gap


def test_kiklient_har_noyaktig_fire_operasjoner():
    operasjoner = {
        navn
        for navn, verdi in vars(port.KIKlient).items()
        if callable(verdi) and not navn.startswith("_")
    }
    assert operasjoner == {"gap_analyse", "brev", "cv_forbedring", "nokkelord_forklaring"}


@pytest.mark.parametrize(
    ("operasjon", "parametere"),
    [
        ("gap_analyse", ["cv_tekst", "annonse", "sprak"]),
        ("brev", ["cv_tekst", "annonse", "innstillinger", "mangler"]),
        ("cv_forbedring", ["cv_tekst", "annonse", "sprak", "mangler"]),
        ("nokkelord_forklaring", ["cv_tekst", "annonse", "sprak", "resultat"]),
    ],
)
def test_signaturene_fra_ad3(operasjon, parametere):
    signatur = inspect.signature(getattr(port.KIKlient, operasjon))
    assert list(signatur.parameters)[1:] == parametere


def test_kifeil_har_de_seks_underklassene():
    underklasser = {klasse.__name__ for klasse in port.KIFeil.__subclasses__()}
    assert underklasser == {
        "KITidsavbrudd",
        "KIForbruksgrense",
        "KIUgyldigNokkel",
        "KIUtilgjengelig",
        "KIUgyldigSvar",
        "IkkeITestmodus",
    }

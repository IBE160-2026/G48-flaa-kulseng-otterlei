"""AD-3, AD-16: typene og feilene i KI-grensesnittet.

Feltnavnene er de promptene i ki/prompter/ forutsetter (ki/prompter/README.md).
"""

import inspect
from typing import get_args

import pytest
from pydantic import ValidationError

from ki import port
from ki.modeller import (
    Brev,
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
    assert set(Brev.model_fields) == {"avsnitt", "punkter"}
    assert set(CVForslag.model_fields) == {"del_av_cv", "forslag"}
    assert set(CVForbedringer.model_fields) == {"forslag"}
    assert set(Omformulering.model_fields) == {"nokkelord", "forslag"}
    assert set(Forklaring.model_fields) == {"forklaring", "omformuleringer"}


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

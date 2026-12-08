"""AD-8, AD-9: `analyse.models.Brev` passer med `ki.modeller.Brev` fra story 5.1.

Story 5.4 lagrer KI-svaret med `model_dump(mode="json")` i Django-modellen og
leser det ut igjen med `model_validate()`. Testene sjekker at feltnavnene og
verdiene for `svarform` er de samme i begge, og at en rundtur gir det samme
brevet. Forslag fra Ole i gjennomgangen av #111, på samme måte som testen av
`kjerne.valg` og `Innstillinger` i `ki/tests/test_modeller.py`.
"""

from typing import get_args

import pytest

from analyse.models import Analyse, Brev
from dokumenter.models import CV
from ki import modeller as ki_modeller
from kontoer.models import Bruker

FULLT_UTKAST = ki_modeller.Brev(
    svarform="fullt_utkast",
    avsnitt=["Første avsnitt.", "Med vennlig hilsen\nKari Nordmann"],
    punkter=[],
)
KUN_FORSLAG = ki_modeller.Brev(
    svarform="kun_forslag",
    avsnitt=[],
    punkter=["Nevn Python fra bachelorprosjektet.", "Vis til Git i emnet IBE160."],
)


def test_django_modellen_har_alle_feltene_i_ki_brev():
    django_felt = {felt.name for felt in Brev._meta.get_fields()}
    assert set(ki_modeller.Brev.model_fields) <= django_felt


def test_svarform_har_de_samme_verdiene():
    felt = Brev._meta.get_field("svarform")
    verdier = set(get_args(ki_modeller.Brev.model_fields["svarform"].annotation))
    assert {verdi for verdi, _ in felt.choices} == verdier
    assert felt.max_length >= max(len(verdi) for verdi in verdier)


@pytest.mark.django_db
@pytest.mark.parametrize("ki_brev", [FULLT_UTKAST, KUN_FORSLAG], ids=["fullt_utkast", "kun_forslag"])
def test_rundtur_gjennom_databasen_gir_samme_brev(ki_brev):
    bruker = Bruker.objects.create_user("ola@eksempel.no", "passord123")
    cv = CV.objects.create(bruker=bruker, filnavn="cv.txt", fil=b"CV", tekst="CV")
    analyse = Analyse.objects.create(cv=cv)

    Brev.objects.create(analyse=analyse, tone="formell", **ki_brev.model_dump(mode="json"))

    lagret = Brev.objects.get(analyse=analyse)
    ut = ki_modeller.Brev.model_validate(
        {navn: getattr(lagret, navn) for navn in ki_modeller.Brev.model_fields}
    )
    assert ut == ki_brev

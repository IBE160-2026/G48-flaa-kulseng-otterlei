"""FR-1, FR-14, AD-8, AD-22: `siste_steg` i analyse/tjenester.py, og at en ny CV sletter analysen.

`siste_steg` gir 1 uten CV, 2 med CV, 3 med `Analyse` og 4 med `Brev`, bare
for brukeren selv, og uten å lese de krypterte feltene. En ny opplasting med
`dokumenter.tjenester.lagre_cv` sletter `Analyse`, `Brev` og `CVForbedring`
(AD-8). Den testen står her, fordi `dokumenter` ikke importerer `analyse`
(AD-2).
"""

from pathlib import Path

import pytest
from django.conf import settings
from django.db import connection

from analyse.models import Analyse, Brev, CVForbedring
from analyse.tjenester import siste_steg
from dokumenter.models import CV
from dokumenter.tjenester import lagre_cv
from kjerne.feil import BrukerFeil
from kontoer.models import Bruker

pytestmark = pytest.mark.django_db

B_TXT = (Path(settings.EKSEMPLER_DIR) / "B" / "cv.txt").read_bytes()


@pytest.fixture
def emma():
    return Bruker.objects.create_user("emma@eksempel.no", "hemmelig1")


@pytest.fixture
def jonas():
    return Bruker.objects.create_user("jonas@eksempel.no", "hemmelig1")


def lag_til(bruker, steg: int) -> None:
    """Gir brukeren det som trengs for å nå `steg`."""
    if steg >= 2:
        cv = CV.objects.create(bruker=bruker, filnavn="cv.txt", fil=b"CV", tekst="CV")
    if steg >= 3:
        analyse = Analyse.objects.create(cv=cv)
    if steg >= 4:
        Brev.objects.create(analyse=analyse)


@pytest.mark.parametrize("steg", [1, 2, 3, 4])
def test_siste_steg(emma, steg):
    lag_til(emma, steg)
    assert siste_steg(emma) == steg


def test_siste_steg_ser_bare_brukeren_selv(emma, jonas):
    lag_til(jonas, 4)
    assert siste_steg(emma) == 1
    assert siste_steg(jonas) == 4


def test_cv_forbedring_alene_gir_ikke_steg_4(emma):
    lag_til(emma, 3)
    CVForbedring.objects.create(analyse=Analyse.objects.get())
    assert siste_steg(emma) == 3


def test_siste_steg_leser_ikke_de_krypterte_feltene(emma, django_assert_max_num_queries):
    # Uleselige verdier ville gitt Dekrypteringsfeil om feltene ble lest.
    lag_til(emma, 4)
    with connection.cursor() as cursor:
        cursor.execute("UPDATE dokumenter_cv SET filnavn = 'x', fil = 'x', tekst = 'x'")
    with django_assert_max_num_queries(3):
        assert siste_steg(emma) == 4


def test_ny_opplasting_sletter_analysen_og_resten(emma):
    lag_til(emma, 4)
    CVForbedring.objects.create(analyse=Analyse.objects.get())
    lagre_cv(emma, "cv.txt", B_TXT)
    assert CV.objects.count() == 1
    assert not Analyse.objects.exists()
    assert not Brev.objects.exists()
    assert not CVForbedring.objects.exists()
    assert siste_steg(emma) == 2


def test_mislykket_opplasting_beholder_analysen(emma):
    lag_til(emma, 3)
    with pytest.raises(BrukerFeil):
        lagre_cv(emma, "cv.docx", b"PK\x03\x04")
    assert Analyse.objects.exists()
    assert siste_steg(emma) == 3

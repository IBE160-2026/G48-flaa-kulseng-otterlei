"""FR-1, FR-15, AD-8, AD-9, AD-21: CV-en, koblet til brukeren med OneToOne og CASCADE.

Filnavnet, fila og teksten (story 2.1) lagres kryptert og finnes ikke i
klartekst i databasen.
"""

import pytest
from django.db import IntegrityError, connection

from dokumenter.models import CV
from kjerne.kryptering import dekrypter
from kontoer.models import Bruker

FILNAVN = "kari_cv.pdf"
FIL = b"%PDF-1.4 Kari Nordmann"
TEKST = "Kari Nordmann\nBachelor i sykepleie"


@pytest.fixture
def bruker(db):
    return Bruker.objects.create_user("kari@eksempel.no", "passord123")


def lag_cv(bruker) -> CV:
    return CV.objects.create(bruker=bruker, filnavn=FILNAVN, fil=FIL, tekst=TEKST)


def test_brukeren_har_hoyst_en_cv(bruker):
    cv = lag_cv(bruker)
    assert bruker.cv == cv
    with pytest.raises(IntegrityError):
        lag_cv(bruker)


def test_slettet_bruker_sletter_cv_en(bruker):
    lag_cv(bruker)
    bruker.delete()
    assert not CV.objects.exists()


def test_filnavn_fil_og_tekst_leses_tilbake_som_de_ble_lagret(bruker):
    lag_cv(bruker)
    cv = CV.objects.get(bruker=bruker)
    assert (cv.filnavn, cv.fil, cv.tekst) == (FILNAVN, FIL, TEKST)


def test_filnavn_fil_og_tekst_er_kryptert_i_databasen(bruker):
    lag_cv(bruker)
    with connection.cursor() as cursor:
        cursor.execute("SELECT filnavn, fil, tekst FROM dokumenter_cv")
        rad = cursor.fetchone()
    # Hver kolonne er et Fernet-token som dekrypteres til verdien som ble lagret
    for lagret, verdi in zip(rad, [FILNAVN.encode("utf-8"), FIL, TEKST.encode("utf-8")]):
        assert lagret.startswith("gAAAAA")
        assert dekrypter(lagret) == verdi

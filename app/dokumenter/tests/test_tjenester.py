"""FR-1, FR-2, FR-14, FR-15, SM-8, AD-8, AD-9, AD-20: `lagre_cv` og `hent_cv` i dokumenter/tjenester.py.

Dekker tjenestedelen av matrisen i spec-en for story 2.2: gyldig PDF og TXT,
ny opplasting, feil type (også TXT med NUL-byte, #91), PDF uten tekst, for
stor fil, tom tekst og for lang tekst. Ved feil lagres ingenting, og en CV
som finnes fra før, blir stående. `BrukerFeil` har ikke med det
opprinnelige unntaket, filnavnet eller innholdet (AD-9). Filnavn, tekst og
filinnhold finnes ikke i klartekst i `dokumenter_cv` (SM-8). At en ny
opplasting sletter `Analyse`, testes i `analyse/tests/test_tjenester.py`,
fordi `dokumenter` ikke importerer `analyse` (AD-2).
"""

import logging
from pathlib import Path

import pytest
from django.conf import settings
from django.db import connection
from fpdf import FPDF

from dokumenter.models import CV
from dokumenter.pdf_innlesing import les_cv
from dokumenter.tjenester import hent_cv, lagre_cv
from kjerne import meldinger
from kjerne.feil import BrukerFeil
from kjerne.grenser import CV_FIL_MAKS_BYTE, CV_TEKST_MAKS
from kontoer.models import Bruker

pytestmark = pytest.mark.django_db

EKSEMPLER = Path(settings.EKSEMPLER_DIR)
A_PDF = (EKSEMPLER / "A" / "cv.pdf").read_bytes()
B_TXT = (EKSEMPLER / "B" / "cv.txt").read_bytes()


@pytest.fixture
def emma():
    return Bruker.objects.create_user("emma@eksempel.no", "hemmelig1")


@pytest.fixture
def jonas():
    return Bruker.objects.create_user("jonas@eksempel.no", "hemmelig1")


def tom_side_pdf() -> bytes:
    pdf = FPDF()
    pdf.add_page()
    return bytes(pdf.output())


# Gyldige filer


@pytest.mark.parametrize(
    ("filnavn", "innhold"), [("cv.pdf", A_PDF), ("cv.txt", B_TXT)], ids=["A pdf", "B txt"]
)
def test_gyldig_fil_lagres_med_teksten_fra_les_cv(emma, filnavn, innhold):
    cv = lagre_cv(emma, filnavn, innhold)
    lagret = CV.objects.get(bruker=emma)
    assert lagret.pk == cv.pk
    tekst = les_cv(filnavn, innhold).strip()
    assert (lagret.filnavn, lagret.fil, lagret.tekst) == (filnavn, innhold, tekst)


def test_ny_opplasting_erstatter_den_gamle(emma):
    gammel = lagre_cv(emma, "cv.pdf", A_PDF)
    ny = lagre_cv(emma, "cv.txt", B_TXT)
    assert CV.objects.count() == 1
    assert not CV.objects.filter(pk=gammel.pk).exists()
    assert CV.objects.get(bruker=emma).filnavn == "cv.txt"
    assert ny.tekst == les_cv("cv.txt", B_TXT).strip()


def test_ny_opplasting_virker_nar_den_gamle_ikke_kan_dekrypteres(emma):
    # Slettingen leser ikke de krypterte feltene (`.only("pk")`, AD-8).
    lagre_cv(emma, "cv.pdf", A_PDF)
    with connection.cursor() as cursor:
        cursor.execute("UPDATE dokumenter_cv SET filnavn = 'x', fil = 'x', tekst = 'x'")
    lagre_cv(emma, "cv.txt", B_TXT)
    assert CV.objects.get(bruker=emma).filnavn == "cv.txt"


def test_brukerne_har_hver_sin_cv(emma, jonas):
    lagre_cv(emma, "cv.pdf", A_PDF)
    lagre_cv(jonas, "cv.txt", B_TXT)
    assert hent_cv(emma).filnavn == "cv.pdf"
    assert hent_cv(jonas).filnavn == "cv.txt"


def test_hent_cv_uten_cv_gir_none(emma):
    assert hent_cv(emma) is None


# Feil: ingenting lagres, og den gamle CV-en blir stående


@pytest.mark.parametrize(
    ("filnavn", "innhold", "melding"),
    [
        pytest.param("cv.docx", b"PK\x03\x04", meldinger.FIL_FEIL_TYPE, id="docx"),
        pytest.param("cv.pdf", b"Kari Nordmann", meldinger.FIL_FEIL_TYPE, id="pdf uten %PDF-"),
        pytest.param(
            "cv.txt", "Kari".encode("utf-16"), meldinger.FIL_FEIL_TYPE, id="txt med NUL-byte"
        ),
        pytest.param("cv.pdf", tom_side_pdf(), meldinger.PDF_UTEN_TEKST, id="pdf uten tekst"),
        pytest.param(
            "cv.txt", b"a" * (CV_FIL_MAKS_BYTE + 1), meldinger.FIL_FOR_STOR, id="over 5 MB"
        ),
        pytest.param("cv.txt", b"", meldinger.CV_TEKST_TOM, id="tom fil"),
        pytest.param("cv.txt", b"  \r\n\t ", meldinger.CV_TEKST_TOM, id="bare mellomrom"),
        pytest.param(
            "cv.txt", b"a" * (CV_TEKST_MAKS + 1), meldinger.CV_TEKST_FOR_LANG, id="for lang"
        ),
    ],
)
def test_feil_gir_brukerfeil_og_lagrer_ingenting(emma, jonas, filnavn, innhold, melding):
    lagre_cv(jonas, "cv.txt", B_TXT)  # en annen bruker har en CV fra før
    with pytest.raises(BrukerFeil) as feil:
        lagre_cv(emma, filnavn, innhold)
    assert feil.value.melding == melding
    assert hent_cv(emma) is None
    assert CV.objects.count() == 1


def test_feil_beholder_cv_en_som_finnes(emma):
    lagre_cv(emma, "cv.txt", B_TXT)
    with pytest.raises(BrukerFeil):
        lagre_cv(emma, "cv.docx", b"PK\x03\x04")
    assert hent_cv(emma).filnavn == "cv.txt"


def test_tekst_med_akkurat_maks_tegn_og_mange_mellomrom_lagres_uten_mellomrommene(emma):
    # Mellomrom først og sist telles ikke, og de lagres heller ikke.
    fyll = b" \r\n\t" * 250_000  # 1 MB på hver side
    lagre_cv(emma, "cv.txt", fyll + b"a" * CV_TEKST_MAKS + fyll)
    lagret = CV.objects.get(bruker=emma).tekst
    assert lagret == lagret.strip() == "a" * CV_TEKST_MAKS
    assert len(lagret) <= CV_TEKST_MAKS


def test_meldingene_har_ordlyden_fra_spec_en():
    assert meldinger.CV_FIL_MANGLER == "Velg en PDF- eller TXT-fil."
    assert meldinger.CV_TEKST_TOM == "Vi fant ingen tekst i fila."
    assert meldinger.CV_TEKST_FOR_LANG == (
        "CV-teksten er lengre enn 30 000 tegn. Fjern noe av teksten og prøv igjen."
    )
    assert f"{CV_TEKST_MAKS:_}".replace("_", " ") in meldinger.CV_TEKST_FOR_LANG


def test_brukerfeil_fra_odelagt_pdf_har_ikke_med_filnavn_eller_innhold(emma, caplog):
    filnavn = "kari_nordmann_hemmelig.pdf"
    innhold = b"%PDF-1.4\nKari Nordmann HEMMELIG-INNHOLD"
    caplog.set_level(logging.DEBUG)
    with pytest.raises(BrukerFeil) as feil:
        lagre_cv(emma, filnavn, innhold)

    assert feil.value.melding == meldinger.PDF_UTEN_TEKST
    assert str(feil.value) == meldinger.PDF_UTEN_TEKST
    # Det opprinnelige unntaket følger ikke med (`from None`, AD-9).
    assert feil.value.__cause__ is None
    assert feil.value.__suppress_context__ is True
    for tekst in (str(feil.value), repr(feil.value.args), caplog.text):
        assert "kari" not in tekst.lower()
        assert "HEMMELIG" not in tekst


# Kryptering (SM-8)


def test_filnavn_tekst_og_fil_finnes_ikke_i_klartekst(emma):
    filnavn = "sofie_lunde_cv.txt"
    lagre_cv(emma, filnavn, B_TXT)
    with connection.cursor() as cursor:
        cursor.execute("SELECT filnavn, fil, tekst FROM dokumenter_cv")
        rad = cursor.fetchone()
    radtekst = " ".join(rad)
    for klartekst in ("sofie_lunde", "Sofie Lunde", "Kristiansund", "sofie.lunde@example.com"):
        assert klartekst not in radtekst
    assert all(kolonne.startswith("gAAAAA") for kolonne in rad)

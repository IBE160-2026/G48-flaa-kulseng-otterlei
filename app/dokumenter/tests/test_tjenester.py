"""FR-1, FR-2, FR-14, FR-15, FR-16, SM-8, AD-8, AD-9, AD-20: `lagre_cv`, `lagre_cv_tekst`, `har_analyse`, `hent_cv` og `slett_cv` i dokumenter/tjenester.py.

Dekker tjenestedelen av matrisen i spec-en for story 2.2: gyldig PDF og TXT,
ny opplasting, feil type (også TXT med NUL-byte, #91), PDF uten tekst, for
stor fil, tom tekst og for lang tekst. Ved feil lagres ingenting, og en CV
som finnes fra før, blir stående. `BrukerFeil` har ikke med det
opprinnelige unntaket, filnavnet eller innholdet (AD-9). Filnavn, tekst og
filinnhold finnes ikke i klartekst i `dokumenter_cv` (SM-8). At en ny
opplasting sletter `Analyse`, testes i `analyse/tests/test_tjenester.py`,
fordi `dokumenter` ikke importerer `analyse` (AD-2).

Story 2.3: `lagre_cv_tekst` lagrer rettet tekst med LF som linjeskift og
uten mellomrom først og sist, kryptert. Uendret tekst etter `normaliser()`
skriver ingenting. Tom tekst og over `CV_TEKST_MAKS` tegn gir `BrukerFeil`, og
ingenting lagres. Bare brukerens egen CV endres. At endret tekst sletter
analysen, og at uendret tekst beholder den, testes også i
`analyse/tests/test_tjenester.py`.

Story 2.5: `slett_cv` sletter CV-en og beholder kontoen, tåler at brukeren
ikke har noen CV og å bli kalt to ganger (#63 E12), sletter bare brukerens
egen CV, og leser aldri de krypterte feltene, så en CV som ikke kan
dekrypteres, slettes likevel (AD-9). At `Analyse`, `Brev` og `CVForbedring`
slettes med, testes i `analyse/tests/test_slett_dokumenter.py` (AD-2).
"""

import logging
from pathlib import Path

import pytest
from cryptography.fernet import Fernet
from django.conf import settings
from django.db import connection
from django.test import override_settings
from django.test.utils import CaptureQueriesContext
from fpdf import FPDF

from dokumenter.models import CV
from dokumenter.pdf_innlesing import les_cv
from dokumenter.tjenester import har_analyse, hent_cv, lagre_cv, lagre_cv_tekst, slett_cv
from kjerne import meldinger
from kjerne.feil import BrukerFeil, Dekrypteringsfeil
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


# Story 2.3: `lagre_cv_tekst` og `har_analyse` (FR-2, AD-8)


def test_rettet_tekst_lagres_uten_mellomrom_forst_og_sist(emma):
    lagre_cv(emma, "cv.txt", B_TXT)
    cv = lagre_cv_tekst(emma, "  \r\nEmma Haugen\r\n\r\nRettet\rerfaring \n ")
    assert cv.tekst == "Emma Haugen\n\nRettet\nerfaring"
    lagret = CV.objects.get(bruker=emma)
    assert lagret.tekst == "Emma Haugen\n\nRettet\nerfaring"
    # Filnavnet og fila er som før.
    assert (lagret.filnavn, lagret.fil) == ("cv.txt", B_TXT)


def test_rettet_tekst_er_kryptert(emma):
    lagre_cv(emma, "cv.txt", B_TXT)
    lagre_cv_tekst(emma, "Kari Nordmann HEMMELIG")
    with connection.cursor() as cursor:
        cursor.execute("SELECT tekst FROM dokumenter_cv")
        (tekst,) = cursor.fetchone()
    assert "HEMMELIG" not in tekst
    assert tekst.startswith("gAAAAA")


def test_uendret_tekst_etter_normaliser_skriver_ingenting(emma):
    lagre_cv(emma, "cv.txt", b"Emma Haugen\n\nErfaring")
    with CaptureQueriesContext(connection) as sporringer:
        cv = lagre_cv_tekst(emma, " Emma Haugen  \r\n\r\n\r\nErfaring\r\n")
    assert cv.tekst == "Emma Haugen\n\nErfaring"
    # Bare SELECT av CV-en (og savepoints fra transaksjonen): ingen UPDATE
    # og ingen DELETE.
    sql = [sporring["sql"].upper() for sporring in sporringer.captured_queries]
    assert sum(s.startswith("SELECT") for s in sql) == 1
    assert not any(s.startswith(("UPDATE", "DELETE", "INSERT")) for s in sql)


@pytest.mark.parametrize(
    ("tekst", "melding"),
    [
        pytest.param("", meldinger.CV_TEKST_TOM_RETTET, id="tom"),
        pytest.param(" \r\n\t ", meldinger.CV_TEKST_TOM_RETTET, id="bare mellomrom"),
        pytest.param(
            " " + "a" * (CV_TEKST_MAKS + 1) + "\r\n", meldinger.CV_TEKST_FOR_LANG, id="30 001 tegn"
        ),
    ],
)
def test_feil_i_rettet_tekst_lagrer_ingenting(emma, tekst, melding):
    lagre_cv(emma, "cv.txt", B_TXT)
    for_ = CV.objects.get().tekst
    with pytest.raises(BrukerFeil) as feil:
        lagre_cv_tekst(emma, tekst)
    assert feil.value.melding == melding
    assert CV.objects.get().tekst == for_


def test_rettet_tekst_med_akkurat_maks_tegn_lagres(emma):
    lagre_cv(emma, "cv.txt", B_TXT)
    lagre_cv_tekst(emma, "\r\n" + "a" * CV_TEKST_MAKS + "  ")
    assert CV.objects.get().tekst == "a" * CV_TEKST_MAKS


def test_rettet_tekst_endrer_bare_brukerens_egen_cv(emma, jonas):
    lagre_cv(emma, "cv.pdf", A_PDF)
    lagre_cv(jonas, "cv.txt", B_TXT)
    emma_for = CV.objects.get(bruker=emma).tekst
    lagre_cv_tekst(jonas, "Jonas rettet")
    assert CV.objects.get(bruker=jonas).tekst == "Jonas rettet"
    assert CV.objects.get(bruker=emma).tekst == emma_for


def test_rettet_tekst_uten_cv_gir_does_not_exist(emma):
    # Viewet sender brukeren til /cv/ før tjenesten kalles.
    with pytest.raises(CV.DoesNotExist):
        lagre_cv_tekst(emma, "Emma Haugen")
    assert not CV.objects.exists()


def test_har_analyse_uten_analyse(emma):
    assert har_analyse(lagre_cv(emma, "cv.txt", B_TXT)) is False


def test_meldingene_for_rettet_tekst_har_ordlyden_fra_spec_en():
    assert meldinger.CV_TEKST_TOM_RETTET == "Skriv inn CV-teksten, eller last opp en ny fil."
    assert meldinger.CV_TEKST_LAGRET == "CV-teksten er lagret."
    assert meldinger.ANALYSEN_ERSTATTES == "Dette erstatter analysen og utkastet du har nå."


# Story 2.5: `slett_cv` (FR-16, AD-8, AD-9)


def test_slett_cv_sletter_cv_en_og_beholder_kontoen(emma):
    lagre_cv(emma, "cv.txt", B_TXT)
    assert slett_cv(emma) is None
    assert not CV.objects.filter(bruker=emma).exists()
    assert Bruker.objects.filter(pk=emma.pk).exists()


def test_slett_cv_uten_cv_og_to_ganger_gir_ingen_feil(emma):
    # #63 E12: en ny sletting når dokumentene alt er borte.
    slett_cv(emma)
    lagre_cv(emma, "cv.txt", B_TXT)
    slett_cv(emma)
    slett_cv(emma)
    assert not CV.objects.exists()


def test_slett_cv_sletter_bare_brukerens_egen_cv(emma, jonas):
    lagre_cv(emma, "cv.txt", B_TXT)
    jonas_cv = lagre_cv(jonas, "cv.pdf", A_PDF)
    slett_cv(emma)
    assert list(CV.objects.values_list("pk", flat=True)) == [jonas_cv.pk]
    assert CV.objects.get(bruker=jonas).filnavn == "cv.pdf"


def test_slett_cv_leser_ikke_de_krypterte_feltene(emma):
    lagre_cv(emma, "cv.txt", B_TXT)
    with CaptureQueriesContext(connection) as sporringer:
        slett_cv(emma)
    sql = " ".join(sporring["sql"] for sporring in sporringer.captured_queries)
    for kolonne in ("filnavn", "fil", "tekst"):
        assert f'"dokumenter_cv"."{kolonne}"' not in sql
    assert not CV.objects.exists()


def test_slett_cv_virker_nar_cv_en_ikke_kan_dekrypteres(emma):
    with override_settings(KRYPTERINGSNOKKEL=Fernet.generate_key().decode("ascii")):
        lagre_cv(emma, "cv.txt", B_TXT)
    with pytest.raises(Dekrypteringsfeil):
        CV.objects.get(bruker=emma)
    slett_cv(emma)
    assert not CV.objects.exists()
    assert Bruker.objects.filter(pk=emma.pk).exists()


def test_meldingene_for_sletting_har_ordlyden_fra_spec_en():
    assert meldinger.DOKUMENTER_SLETTET == "Dokumentene dine er slettet."
    assert meldinger.DOKUMENTER_SLETT_BEKREFTELSE == (
        "Er du sikker? CV-en, annonsen og resultatet slettes, og det kan ikke angres. "
        "Kontoen din beholdes."
    )

"""FR-1, FR-2, FR-13, FR-14, FR-15, AD-9, AD-10, AD-20, UX-DR8, UX-DR29, UX-DR35: steg 1 på `/cv/`.

Hele matrisen i spec-en for story 2.2 gjennom viewet: steg 1 uten CV,
gyldig PDF og TXT med Post/Redirect/Get, ny opplasting, feil type, PDF uten
tekst, fil over 5 MB, forespørsel over grensen (#74), ingen fil, tom fil og
tom tekst, for lang tekst, ikke innlogget, to brukere og adresser med ID,
`never_cache`, metodene (`GET`, `HEAD`, `POST`), en CV som ikke kan
dekrypteres, og at dokumentinnhold ikke havner i økten, adressen eller
loggen (AD-9). Testene logger inn med `force_login`.
"""

import logging
import re
from html import escape
from pathlib import Path

import pytest
from cryptography.fernet import Fernet
from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse

from dokumenter.models import CV
from dokumenter.tjenester import lagre_cv
from kjerne import meldinger
from kjerne.grenser import CV_FIL_MAKS_BYTE, CV_TEKST_MAKS
from kontoer.models import Bruker

pytestmark = pytest.mark.django_db

EKSEMPLER = Path(settings.EKSEMPLER_DIR)
A_PDF = (EKSEMPLER / "A" / "cv.pdf").read_bytes()
B_TXT = (EKSEMPLER / "B" / "cv.txt").read_bytes()
URL = "/cv/"


@pytest.fixture
def emma():
    return Bruker.objects.create_user("emma@eksempel.no", "hemmelig1")


@pytest.fixture
def jonas():
    return Bruker.objects.create_user("jonas@eksempel.no", "hemmelig1")


@pytest.fixture
def innlogget(client, emma):
    client.force_login(emma)
    return client


def last_opp(client, filnavn, innhold):
    return client.post(URL, {"fil": SimpleUploadedFile(filnavn, innhold)})


def main(html: str) -> str:
    return re.search(r"<main.*?</main>", html, flags=re.S).group(0)


def oppsummering(html: str) -> str:
    treff = re.search(r'<div class="feiloppsummering".*?</div>', html, flags=re.S)
    return treff.group(0) if treff else ""


def input_tag(html: str) -> str:
    return re.search(r'<input[^>]*name="fil"[^>]*>', html).group(0)


# Adressen og tilgang


def test_adressen():
    assert reverse("dokumenter:cv") == URL


@pytest.mark.parametrize("adresse", [URL, "/"])
def test_ikke_innlogget_sendes_til_logg_inn(client, adresse):
    respons = client.get(adresse)
    assert respons.status_code == 302
    assert respons["Location"] == f"/logg-inn/?next={adresse}"


def test_ikke_innlogget_kan_ikke_laste_opp(client):
    respons = last_opp(client, "cv.txt", B_TXT)
    assert respons.status_code == 302
    assert respons["Location"].startswith("/logg-inn/")
    assert not CV.objects.exists()


def test_steg_1_sendes_ikke_med_cache(innlogget):
    assert "no-store" in innlogget.get(URL)["Cache-Control"]
    assert "no-store" in last_opp(innlogget, "cv.docx", b"PK")["Cache-Control"]


def test_godtar_ikke_put(innlogget):
    assert innlogget.put(URL).status_code == 405


def test_godtar_ikke_put_heller_uten_innlogging(client):
    assert client.put(URL).status_code == 405


def test_godtar_head(innlogget):
    assert innlogget.head(URL).status_code == 200


def test_cv_som_ikke_kan_dekrypteres_gir_siden_for_dekrypteringsfeil(innlogget, emma):
    # CV-en er lagret med en annen nøkkel, for eksempel fordi .env er byttet (AD-9).
    with override_settings(KRYPTERINGSNOKKEL=Fernet.generate_key().decode("ascii")):
        lagre_cv(emma, "cv.txt", B_TXT)
    respons = innlogget.get(URL)
    assert respons.status_code == 302
    assert respons["Location"] == reverse("kjerne:dokumenter_uleselige")


# Steg 1 uten CV


def test_steg_1_uten_cv(innlogget):
    respons = innlogget.get(URL)
    html = respons.content.decode()
    assert respons.status_code == 200
    assert "dokumenter/cv.html" in [mal.name for mal in respons.templates]

    assert "<title>Steg 1 av 4: CV – Søknadshjelpen</title>" in html
    assert html.count("<h1") == 1
    assert "<h1>Hvilken CV vil du bruke?</h1>" in html
    assert "<p>Last opp CV-en din, så henter vi ut teksten.</p>" in html
    assert 'data-steg="1"' in html

    # Fremdriftslinjen: steg 1 er aktivt, og resten er låst (steg 2 finnes
    # ikke før Epic 3).
    assert 'aria-current="step"' in html
    assert html.count("(ikke tilgjengelig ennå)") == 3
    assert "(fullført)" not in html

    skjema = re.search(r"<form[^>]*enctype[^>]*>", html).group(0)
    assert 'method="post"' in skjema
    assert f'action="{URL}"' in skjema
    assert 'enctype="multipart/form-data"' in skjema

    assert '<label for="id_fil">CV-fil</label>' in html
    assert '<p class="hjelpetekst" id="id_fil_helptext">PDF eller TXT, maks 5 MB.</p>' in html
    felt = input_tag(html)
    assert 'type="file"' in felt
    assert 'accept=".pdf,.txt,application/pdf,text/plain"' in felt
    assert 'aria-describedby="id_fil_helptext"' in felt
    assert re.search(r"\srequired[\s>]", felt)
    assert "aria-invalid" not in felt
    assert '<button type="submit" class="knapp knapp--hoved">Last opp</button>' in html

    assert "Sjekk at teksten ble riktig" not in html
    assert "<textarea" not in html
    assert "Noe må rettes" not in html


def test_ingen_knapper_fra_senere_stories(innlogget):
    lagre_cv(Bruker.objects.get(), "cv.txt", B_TXT)
    html = main(innlogget.get(URL).content.decode())
    for tekst in ("Bruk denne og gå videre", "Last opp ny", "Vil du bruke", "Eksempel A", "Slett"):
        assert tekst not in html


# Gyldige filer


@pytest.mark.parametrize(
    ("filnavn", "innhold", "fra_teksten"),
    [
        ("cv.pdf", A_PDF, "Emma Haugen"),
        ("cv.txt", B_TXT, "Sofie Lunde"),
    ],
    ids=["A pdf", "B txt"],
)
def test_gyldig_fil_lagres_og_teksten_vises(innlogget, emma, filnavn, innhold, fra_teksten):
    respons = last_opp(innlogget, filnavn, innhold)
    assert respons.status_code == 302
    assert respons["Location"] == URL

    cv = CV.objects.get(bruker=emma)
    assert (cv.filnavn, cv.fil) == (filnavn, innhold)

    html = innlogget.get(URL).content.decode()
    assert '<h2 id="cv-tekst-tittel">Sjekk at teksten ble riktig</h2>' in html
    assert f"<strong>{filnavn}</strong>" in html
    tekstfelt = re.search(r"<textarea[^>]*>(.*?)</textarea>", html, flags=re.S)
    assert 'class="felt"' in tekstfelt.group(0)
    assert 'aria-labelledby="cv-tekst-tittel"' in tekstfelt.group(0)
    assert fra_teksten in tekstfelt.group(1)
    # Fortsatt bare steg 1 i fremdriftslinjen, og ingen lagreknapp (story 2.3)
    assert "(fullført)" not in html
    assert html.count("<button") == 2  # «Last opp» og «Logg ut»


def test_teksten_i_tekstfeltet_er_lik_den_lagrede(innlogget, emma):
    innhold = "\n  Kari <b>Nordmann</b> & co\n\nØkonomi <i>og</i> drift\n".encode("utf-8")
    last_opp(innlogget, "cv.txt", innhold)
    lagret = CV.objects.get().tekst
    assert lagret == "Kari <b>Nordmann</b> & co\n\nØkonomi <i>og</i> drift"

    html = innlogget.get(URL).content.decode()
    tekstfelt = re.search(r"<textarea[^>]*>(.*?)</textarea>", html, flags=re.S)
    # Nettleseren fjerner linjeskiftet rett etter <textarea>, så det må stå der.
    assert tekstfelt.group(1) == "\n" + escape(lagret)
    assert "<b>Nordmann</b>" not in html


def test_ny_opplasting_erstatter_den_gamle(innlogget, emma):
    last_opp(innlogget, "cv.pdf", A_PDF)
    last_opp(innlogget, "cv.txt", B_TXT)
    assert CV.objects.count() == 1
    assert CV.objects.get(bruker=emma).filnavn == "cv.txt"
    assert "<strong>cv.txt</strong>" in innlogget.get(URL).content.decode()


# Feil


def tom_side_pdf() -> bytes:
    from fpdf import FPDF

    pdf = FPDF()
    pdf.add_page()
    return bytes(pdf.output())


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
            "cv.txt", b"a" * (CV_FIL_MAKS_BYTE + 1), meldinger.FIL_FOR_STOR, id="fil over 5 MB"
        ),
        pytest.param("cv.txt", b"   \r\n ", meldinger.CV_TEKST_TOM, id="bare mellomrom"),
        pytest.param(
            "cv.txt", b"a" * (CV_TEKST_MAKS + 1), meldinger.CV_TEKST_FOR_LANG, id="for lang tekst"
        ),
    ],
)
def test_feil_vises_i_oppsummeringen_og_ingenting_lagres(innlogget, filnavn, innhold, melding):
    respons = last_opp(innlogget, filnavn, innhold)
    html = respons.content.decode()
    assert respons.status_code == 200
    assert "<h2 id=\"feiloppsummering-tittel\">Noe må rettes</h2>" in html
    assert f"<li>{melding}</li>" in oppsummering(html)
    assert "<title>Feil: Steg 1 av 4: CV – Søknadshjelpen</title>" in html
    assert not CV.objects.exists()


def test_feil_beholder_cv_en_som_finnes(innlogget, emma):
    last_opp(innlogget, "cv.txt", B_TXT)
    respons = last_opp(innlogget, "cv.docx", b"PK\x03\x04")
    assert respons.status_code == 200
    assert CV.objects.get(bruker=emma).filnavn == "cv.txt"
    # Teksten fra den lagrede CV-en vises fortsatt under feilen.
    assert "Sofie Lunde" in respons.content.decode()


def test_foresporsel_over_grensen_gir_for_stor_fil(innlogget):
    # Issue #74: over FILE_UPLOAD_MAX_MEMORY_SIZE kommer ingen fil i
    # request.FILES. Viewet sjekker CONTENT_LENGTH før skjemaet.
    innhold = b"a" * (settings.FILE_UPLOAD_MAX_MEMORY_SIZE + 1)
    respons = last_opp(innlogget, "cv.txt", innhold)
    html = respons.content.decode()
    assert respons.status_code == 200
    assert f"<li>{meldinger.FIL_FOR_STOR}</li>" in oppsummering(html)
    # Brukeren valgte en fil, så «Velg en fil» ville vært feil.
    assert meldinger.CV_FIL_MANGLER not in html
    assert not CV.objects.exists()


def test_ingen_fil_gir_feil_som_lenker_til_feltet(innlogget):
    respons = innlogget.post(URL, {})
    html = respons.content.decode()
    assert respons.status_code == 200
    assert f'<li><a href="#id_fil">{meldinger.CV_FIL_MANGLER}</a></li>' in oppsummering(html)
    felt = input_tag(html)
    assert 'aria-invalid="true"' in felt
    assert "id_fil_error" in felt
    assert f'<div id="id_fil_error"><p class="feltfeil">{meldinger.CV_FIL_MANGLER}</p></div>' in html
    assert not CV.objects.exists()


def test_tom_fil_gir_tom_tekst(innlogget):
    respons = last_opp(innlogget, "cv.txt", b"")
    html = respons.content.decode()
    assert respons.status_code == 200
    assert meldinger.CV_TEKST_TOM in oppsummering(html)
    assert not CV.objects.exists()


# To brukere og adresser med ID (FR-14, AD-10)


def test_bruker_ser_bare_sin_egen_cv(client, emma, jonas):
    lagre_cv(emma, "emma.txt", "Emma sin CV".encode("utf-8"))
    lagre_cv(jonas, "jonas.txt", "Jonas sin CV".encode("utf-8"))
    client.force_login(emma)

    for adresse in (URL, f"{URL}?bruker={jonas.pk}", f"{URL}?bruker=2"):
        html = client.get(adresse).content.decode()
        assert "Emma sin CV" in html
        assert "Jonas sin CV" not in html
        assert "jonas.txt" not in html


def test_adresse_med_id_gir_404(innlogget, jonas):
    lagre_cv(jonas, "jonas.txt", "Jonas sin CV".encode("utf-8"))
    for adresse in (f"/cv/{jonas.pk}/", "/cv/2/"):
        assert innlogget.get(adresse).status_code == 404


def test_opplasting_endrer_ikke_en_annen_brukers_cv(innlogget, jonas):
    lagre_cv(jonas, "jonas.txt", "Jonas sin CV".encode("utf-8"))
    innlogget.post(f"{URL}?bruker={jonas.pk}", {"fil": SimpleUploadedFile("cv.txt", B_TXT)})
    assert CV.objects.get(bruker=jonas).tekst == "Jonas sin CV"
    assert CV.objects.count() == 2


# Dokumentinnhold i økt, adresse og logg (AD-9)


def test_innholdet_havner_ikke_i_okten_eller_adressen(innlogget):
    respons = last_opp(innlogget, "sofie_lunde.txt", B_TXT)
    assert "sofie" not in respons["Location"].lower()
    okt = str(dict(innlogget.session.items()))
    assert "sofie" not in okt.lower()
    assert "Kristiansund" not in okt
    # Ingen Django-melding med innholdet på neste side
    html = innlogget.get(URL).content.decode()
    assert 'role="status"' not in html


def test_odelagt_pdf_logger_ikke_filnavn_eller_innhold(innlogget, caplog):
    caplog.set_level(logging.DEBUG)
    respons = last_opp(innlogget, "kari_hemmelig.pdf", b"%PDF-1.4\nHEMMELIG-INNHOLD")
    assert meldinger.PDF_UTEN_TEKST in respons.content.decode()
    assert "kari_hemmelig" not in caplog.text
    assert "HEMMELIG-INNHOLD" not in caplog.text
    assert "kari_hemmelig" not in respons.content.decode()

"""FR-1, FR-2, FR-13, FR-14, FR-15, AD-9, AD-10, AD-20, UX-DR8, UX-DR9, UX-DR29, UX-DR35: steg 1 på `/cv/` og `/cv/tekst/`.

Hele matrisen i spec-en for story 2.2 gjennom viewet: steg 1 uten CV,
gyldig PDF og TXT med Post/Redirect/Get, ny opplasting, feil type, PDF uten
tekst, fil over 5 MB, forespørsel over grensen (#74), ingen fil, tom fil og
tom tekst, for lang tekst, ikke innlogget, to brukere og adresser med ID,
`never_cache`, metodene (`GET`, `HEAD`, `POST`), en CV som ikke kan
dekrypteres, og at dokumentinnhold ikke havner i økten, adressen eller
loggen (AD-9).

Matrisen i spec-en for story 2.3: steg 1 med lagret CV («Vil du bruke
<filnavn>?», tekstfeltet, «Bruk denne og gå videre» og «Last opp ny»),
«Last opp ny» (`?ny=1`), rettet tekst med Post/Redirect/Get og «CV-teksten
er lagret.» (fra story 3.2 sendes brukeren til steg 2, `/analyse/`, der
meldingen vises), tom og for lang tekst, `POST` uten CV, metodene, `never_cache`,
to brukere, og at teksten ikke havner i meldingen, adressen eller økten.
Varselet når en `Analyse` finnes, testes i `analyse/tests/test_views.py`,
fordi `dokumenter` ikke importerer `analyse` (AD-2). Testene logger inn med
`force_login`, utenom testen av ny innlogging.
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
TEKST_URL = "/cv/tekst/"
# «Bruk denne og gå videre» sender til steg 2 fra story 3.2 (AD-22).
STEG2_URL = "/analyse/"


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


def tekstfelt(html: str) -> re.Match:
    return re.search(r"<textarea[^>]*>(.*?)</textarea>", html, flags=re.S)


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


def test_opplasting_virker_nar_den_gamle_cv_en_ikke_kan_dekrypteres(innlogget, emma):
    # Viewet leser ikke den gamle CV-en før opplastingen, og `lagre_cv`
    # sletter den med `.only("pk")` (AD-8, AD-9).
    with override_settings(KRYPTERINGSNOKKEL=Fernet.generate_key().decode("ascii")):
        lagre_cv(emma, "gammel.txt", B_TXT)
    respons = last_opp(innlogget, "cv.pdf", A_PDF)
    assert respons.status_code == 302
    assert respons["Location"] == URL
    assert CV.objects.get(bruker=emma).filnavn == "cv.pdf"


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
    # Sletting kommer i story 2.5. Eksempelknappene (story 2.4) testes i
    # analyse/tests/test_eksempel.py, fordi de bruker `ki` (AD-2).
    lagre_cv(Bruker.objects.get(), "cv.txt", B_TXT)
    for adresse in (URL, f"{URL}?ny=1"):
        assert "Slett" not in main(innlogget.get(adresse).content.decode())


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
    assert f"<h1>Vil du bruke {filnavn}?</h1>" in html
    assert '<label for="id_tekst">Sjekk at teksten ble riktig</label>' in html
    felt = tekstfelt(html)
    assert 'class="felt"' in felt.group(0)
    assert fra_teksten in felt.group(1)
    # Med CV er steg 2 en lenke i fremdriftslinjen, og steg 3 er låst
    # (`siste_steg` fra analyse.context_processors, story 3.2).
    assert '<a class="fremdrift-celle" href="/analyse/">' in html
    assert '<a class="fremdrift-celle" href="/resultat/">' not in html


def test_teksten_i_tekstfeltet_er_lik_den_lagrede(innlogget, emma):
    innhold = "\n  Kari <b>Nordmann</b> & co\n\nØkonomi <i>og</i> drift\n".encode("utf-8")
    last_opp(innlogget, "cv.txt", innhold)
    lagret = CV.objects.get().tekst
    assert lagret == "Kari <b>Nordmann</b> & co\n\nØkonomi <i>og</i> drift"

    html = innlogget.get(URL).content.decode()
    # Nettleseren fjerner linjeskiftet rett etter <textarea>, så det må stå der.
    assert tekstfelt(html).group(1) == "\n" + escape(lagret)
    assert "<b>Nordmann</b>" not in html


def test_ny_opplasting_erstatter_den_gamle(innlogget, emma):
    last_opp(innlogget, "cv.pdf", A_PDF)
    last_opp(innlogget, "cv.txt", B_TXT)
    assert CV.objects.count() == 1
    assert CV.objects.get(bruker=emma).filnavn == "cv.txt"
    assert "<h1>Vil du bruke cv.txt?</h1>" in innlogget.get(URL).content.decode()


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
    html = respons.content.decode()
    assert respons.status_code == 200
    assert CV.objects.get(bruker=emma).filnavn == "cv.txt"
    # Feilen vises i opplastingen, som har «Tilbake» til den lagrede CV-en.
    assert f"<li>{meldinger.FIL_FEIL_TYPE}</li>" in oppsummering(html)
    assert "<h1>Hvilken CV vil du bruke?</h1>" in html
    assert f'<a class="knapp knapp--sekundaer" href="{URL}">Tilbake</a>' in html
    assert "<textarea" not in html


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


# Story 2.3: steg 1 med lagret CV (FR-2, UX-DR9)


def rett(client, tekst, adresse=TEKST_URL):
    return client.post(adresse, {"tekst": tekst})


def test_adressen_for_rettet_tekst():
    assert reverse("dokumenter:cv_tekst") == TEKST_URL


def test_steg_1_med_lagret_cv(innlogget, emma):
    lagre_cv(emma, "cv.txt", B_TXT)
    respons = innlogget.get(URL)
    html = respons.content.decode()
    assert respons.status_code == 200

    assert html.count("<h1") == 1
    assert "<h1>Vil du bruke cv.txt?</h1>" in html
    # Bare ett skjema: tekstfeltet, ikke filfeltet (#63 B8b)
    assert html.count("<form") == 2  # skjemaet og «Logg ut»
    assert 'name="fil"' not in html
    assert "Hvilken CV vil du bruke?" not in html

    skjema = re.search(r'<form[^>]*action="/cv/tekst/"[^>]*>', html).group(0)
    assert 'method="post"' in skjema
    assert "enctype" not in skjema

    assert '<label for="id_tekst">Sjekk at teksten ble riktig</label>' in html
    felt = tekstfelt(html)
    assert 'name="tekst"' in felt.group(0)
    assert 'rows="20"' in felt.group(0)
    assert 'class="felt"' in felt.group(0)
    assert 'id="id_tekst"' in felt.group(0)
    assert "maxlength" not in felt.group(0)
    assert "aria-invalid" not in felt.group(0)
    assert felt.group(1) == "\n" + escape(CV.objects.get().tekst)

    assert '<button type="submit" class="knapp knapp--hoved">Bruk denne og gå videre</button>' in html
    assert f'<a class="knapp knapp--sekundaer" href="{URL}?ny=1">Last opp ny</a>' in html
    # Uten analyse står ikke varselet (det testes i analyse/tests/test_views.py).
    assert meldinger.ANALYSEN_ERSTATTES not in html
    assert "Noe må rettes" not in html


def test_last_opp_ny_viser_filfeltet_og_tilbake(innlogget, emma):
    lagre_cv(emma, "cv.txt", B_TXT)
    respons = innlogget.get(f"{URL}?ny=1")
    html = respons.content.decode()
    assert respons.status_code == 200
    assert "<h1>Hvilken CV vil du bruke?</h1>" in html
    assert 'name="fil"' in html
    assert "<textarea" not in html
    assert "Bruk denne og gå videre" not in html
    assert f'<a class="knapp knapp--sekundaer" href="{URL}">Tilbake</a>' in html
    assert '<button type="submit" class="knapp knapp--hoved">Last opp</button>' in html
    # CV-en slettes ikke før en ny fil er lastet opp.
    assert CV.objects.get(bruker=emma).filnavn == "cv.txt"


def test_last_opp_ny_uten_cv_har_ikke_tilbake(innlogget):
    html = innlogget.get(f"{URL}?ny=1").content.decode()
    assert "<h1>Hvilken CV vil du bruke?</h1>" in html
    assert "Tilbake" not in main(html)


def test_last_opp_ny_erstatter_cv_en(innlogget, emma):
    lagre_cv(emma, "cv.pdf", A_PDF)
    respons = last_opp(innlogget, "cv.txt", B_TXT)
    assert respons["Location"] == URL
    assert "<h1>Vil du bruke cv.txt?</h1>" in innlogget.get(URL).content.decode()


def test_rettet_tekst_lagres_med_post_redirect_get(innlogget, emma):
    lagre_cv(emma, "cv.txt", B_TXT)
    respons = rett(innlogget, "  Emma Haugen\r\n\r\nRettet erfaring  ")
    assert respons.status_code == 302
    assert respons["Location"] == STEG2_URL
    assert CV.objects.get(bruker=emma).tekst == "Emma Haugen\n\nRettet erfaring"

    html = innlogget.get(STEG2_URL).content.decode()
    melding = re.search(r'<div class="melding" role="status">.*?</div>', html, flags=re.S)
    assert f"<p>{meldinger.CV_TEKST_LAGRET}</p>" in melding.group(0)
    # Meldingen vises bare én gang, og steg 1 viser den rettede teksten.
    html = innlogget.get(URL).content.decode()
    assert meldinger.CV_TEKST_LAGRET not in html
    assert "<h1>Vil du bruke cv.txt?</h1>" in html
    assert tekstfelt(html).group(1) == "\nEmma Haugen\n\nRettet erfaring"


def test_uendret_tekst_gir_samme_melding(innlogget, emma):
    lagre_cv(emma, "cv.txt", b"Emma Haugen\n\nErfaring")
    respons = rett(innlogget, "Emma Haugen  \r\n\r\n\r\nErfaring\r\n")
    assert respons["Location"] == STEG2_URL
    assert CV.objects.get(bruker=emma).tekst == "Emma Haugen\n\nErfaring"
    assert meldinger.CV_TEKST_LAGRET in innlogget.get(STEG2_URL).content.decode()


@pytest.mark.parametrize(
    ("tekst", "melding", "lenke"),
    [
        pytest.param("", meldinger.CV_TEKST_TOM_RETTET, True, id="tom"),
        pytest.param(" \r\n\t ", meldinger.CV_TEKST_TOM_RETTET, True, id="bare mellomrom"),
        pytest.param(
            "  " + "a" * (CV_TEKST_MAKS + 1) + "  ",
            meldinger.CV_TEKST_FOR_LANG,
            False,
            id="30 001 tegn",
        ),
    ],
)
def test_feil_i_rettet_tekst_vises_og_ingenting_lagres(innlogget, emma, tekst, melding, lenke):
    lagre_cv(emma, "cv.txt", B_TXT)
    for_ = CV.objects.get().tekst
    respons = rett(innlogget, tekst)
    html = respons.content.decode()
    assert respons.status_code == 200
    assert "<title>Feil: Steg 1 av 4: CV – Søknadshjelpen</title>" in html
    assert '<h2 id="feiloppsummering-tittel">Noe må rettes</h2>' in html
    if lenke:
        # Feltfeil lenker til tekstfeltet.
        assert f'<li><a href="#id_tekst">{melding}</a></li>' in oppsummering(html)
        assert 'aria-invalid="true"' in tekstfelt(html).group(0)
    else:
        assert f"<li>{melding}</li>" in oppsummering(html)
    # Fortsatt steg 1 med lagret CV, og brukerens tekst står i feltet.
    assert "<h1>Vil du bruke cv.txt?</h1>" in html
    assert tekstfelt(html).group(1) == "\n" + escape(tekst)
    assert CV.objects.get().tekst == for_


def test_akkurat_maks_tegn_lagres(innlogget, emma):
    lagre_cv(emma, "cv.txt", B_TXT)
    rett(innlogget, "\r\n " + "a" * CV_TEKST_MAKS + " \r\n")
    assert CV.objects.get().tekst == "a" * CV_TEKST_MAKS


def test_rettet_tekst_uten_cv_sender_til_steg_1(innlogget):
    respons = rett(innlogget, "Emma Haugen")
    assert respons.status_code == 302
    assert respons["Location"] == URL
    assert not CV.objects.exists()


def test_rettet_tekst_uten_innlogging_sender_til_logg_inn(client, emma):
    lagre_cv(emma, "cv.txt", B_TXT)
    for_ = CV.objects.get().tekst
    respons = rett(client, "Endret")
    assert respons.status_code == 302
    assert respons["Location"].startswith("/logg-inn/")
    assert CV.objects.get().tekst == for_


@pytest.mark.parametrize("metode", ["get", "head", "put", "delete"])
def test_rettet_tekst_godtar_bare_post(innlogget, metode):
    assert getattr(innlogget, metode)(TEKST_URL).status_code == 405


@pytest.mark.parametrize("metode", ["get", "head", "put"])
def test_rettet_tekst_godtar_bare_post_ogsa_uten_innlogging(client, metode):
    # Metoden sjekkes før innloggingen.
    assert getattr(client, metode)(TEKST_URL).status_code == 405


def test_rettet_tekst_sendes_ikke_med_cache(innlogget, emma):
    lagre_cv(emma, "cv.txt", B_TXT)
    assert "no-store" in rett(innlogget, "Rettet")["Cache-Control"]
    assert "no-store" in rett(innlogget, "  ")["Cache-Control"]
    assert "no-store" in innlogget.get(f"{URL}?ny=1")["Cache-Control"]


def test_rettet_tekst_endrer_bare_brukerens_egen_cv(client, emma, jonas):
    lagre_cv(emma, "emma.txt", "Emma sin CV".encode("utf-8"))
    lagre_cv(jonas, "jonas.txt", "Jonas sin CV".encode("utf-8"))
    client.force_login(jonas)
    for adresse in (TEKST_URL, f"{TEKST_URL}?bruker={emma.pk}"):
        assert rett(client, "Jonas rettet", adresse)["Location"] == STEG2_URL
    assert CV.objects.get(bruker=jonas).tekst == "Jonas rettet"
    assert CV.objects.get(bruker=emma).tekst == "Emma sin CV"


def test_adresse_med_id_for_rettet_tekst_gir_404(innlogget, jonas):
    lagre_cv(jonas, "jonas.txt", "Jonas sin CV".encode("utf-8"))
    for adresse in (f"/cv/tekst/{jonas.pk}/", "/cv/2/tekst/"):
        assert rett(innlogget, "Endret", adresse).status_code == 404
    assert CV.objects.get(bruker=jonas).tekst == "Jonas sin CV"


def test_rettet_tekst_havner_ikke_i_adressen_meldingen_eller_okten(innlogget, emma, caplog):
    caplog.set_level(logging.DEBUG)
    lagre_cv(emma, "cv.txt", B_TXT)
    respons = rett(innlogget, "HEMMELIG-RETTET Kari Nordmann")
    assert "HEMMELIG" not in respons["Location"]
    assert "HEMMELIG" not in str(dict(innlogget.session.items()))
    assert "HEMMELIG" not in respons.cookies.output()
    assert "HEMMELIG" not in caplog.text
    html = innlogget.get(URL).content.decode()
    melding = re.search(r'<div class="melding" role="status">.*?</div>', html, flags=re.S)
    assert "HEMMELIG" not in melding.group(0)


def test_rettet_tekst_vises_etter_ny_innlogging(client, emma):
    # Akseptansekriteriet i spec-en for story 2.3
    lagre_cv(emma, "cv.txt", B_TXT)
    client.force_login(emma)
    rett(client, "Emma Haugen\n\nRettet tekst")
    client.post(reverse("kontoer:logg_ut"))

    respons = client.post(
        reverse("kontoer:logg_inn"),
        {"username": "emma@eksempel.no", "password": "hemmelig1"},
        follow=True,
    )
    html = respons.content.decode()
    assert respons.redirect_chain[-1] == (URL, 302)
    assert "<h1>Vil du bruke cv.txt?</h1>" in html
    assert tekstfelt(html).group(1) == "\nEmma Haugen\n\nRettet tekst"

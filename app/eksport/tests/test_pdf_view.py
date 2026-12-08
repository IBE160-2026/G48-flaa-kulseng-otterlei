"""FR-23, NFR-4, AD-10, AD-13, AD-20, AD-22: nedlastingen som PDF (story 7.3).

`POST /resultat/brev/eksport/` (`eksport:brev`) med `format=pdf` svarer med
`application/pdf`. Fullt utkast gir avsnitt i `soknadsbrev.pdf`, og kun
forslag en punktliste i `brevforslag.pdf`, etter `Brev.svarform`. `lang` i
PDF-en kommer fra `Analyse.sprak`. Skjemaet, oppdelingen og feilene er de
samme som for Markdown (story 7.2): tom eller for lang tekst og ukjent format
gir steg 4 på nytt med status 200 og feiloppsummeringen. Teksten lagres ikke
i `Brev`, i økten, i Django-meldinger eller i logger, og ingen KI kalles.
Hjelperne kommer fra `test_markdown_view.py`. Testene lager `Brev`-radene
selv (AD-17).
"""

import io
import logging

import pdfplumber
import pytest

from eksport.tests.test_markdown_view import (
    feiloppsummering,
    innhold,
    lag_brev,
    lag_bruker,
    send,
    tekstfeltet,
)
from kjerne import meldinger
from kjerne.grenser import BREV_MAKS
from kjerne.valg import Sprak, Svarform

pytestmark = pytest.mark.django_db

HEMMELIG = "Hilsen Ærlig Øystein Ås, redigert 🦊"


def send_pdf(client, bruker, brevtekst):
    return send(client, bruker, brevtekst, format_="pdf")


def les(respons) -> pdfplumber.PDF:
    return pdfplumber.open(io.BytesIO(respons.content))


def tekst(respons) -> str:
    with les(respons) as pdf:
        return "\n".join(side.extract_text() for side in pdf.pages)


@pytest.fixture
def emma():
    return lag_bruker()


@pytest.fixture
def utkast(emma):
    return lag_brev(emma, svarform=Svarform.FULLT_UTKAST, avsnitt=["Første.", "Andre."])


@pytest.fixture
def forslag(emma):
    return lag_brev(emma, svarform=Svarform.KUN_FORSLAG, punkter=["Første.", "Andre."])


# Matrisen i spec-en


def test_fullt_utkast_gir_soknadsbrev_pdf_med_alle_tegnene(client, emma, utkast):
    respons = send_pdf(client, emma, "Hei – «sitat» “quote” ’ • æøå\r\n\r\nHilsen\nÆrlig Øystein Ås")
    assert respons.status_code == 200
    assert respons["Content-Type"] == "application/pdf"
    assert respons["Content-Disposition"] == 'attachment; filename="soknadsbrev.pdf"'
    assert respons.content.startswith(b"%PDF-")
    assert tekst(respons) == "Hei – «sitat» “quote” ’ • æøå\nHilsen\nÆrlig Øystein Ås"


def test_kun_forslag_gir_brevforslag_pdf_med_punktliste(client, emma, forslag):
    respons = send_pdf(client, emma, "– Nevn Python.\n- Nevn Git.")
    assert respons.status_code == 200
    assert respons["Content-Type"] == "application/pdf"
    assert respons["Content-Disposition"] == 'attachment; filename="brevforslag.pdf"'
    assert tekst(respons) == "• Nevn Python.\n• Nevn Git."


def test_naer_grensen_gir_flere_sider_med_hele_teksten(client, emma, utkast):
    avsnitt = ("Jeg søker stillingen med æ, ø og å. " * 40).strip()
    brevtekst = "\r\n\r\n".join([avsnitt] * (BREV_MAKS // (len(avsnitt) + 2)))
    assert BREV_MAKS - 1500 < len(brevtekst.replace("\r\n", "\n")) <= BREV_MAKS
    respons = send_pdf(client, emma, brevtekst)
    assert respons.status_code == 200
    with les(respons) as pdf:
        assert len(pdf.pages) > 1
    assert " ".join(tekst(respons).split()) == " ".join(brevtekst.split())


def test_tegn_som_mangler_i_fonten_gir_pdf_med_resten(client, emma, utkast, caplog):
    caplog.set_level(logging.DEBUG)
    respons = send_pdf(client, emma, "Hei 🦊 og 中.\n\nHilsen Ås")
    assert respons.status_code == 200
    lest = tekst(respons)
    assert "🦊" not in lest and "中" not in lest
    assert "Hei" in lest and "Hilsen Ås" in lest
    assert "🦊" not in caplog.text and "中" not in caplog.text


@pytest.mark.parametrize("sprak", [Sprak.NORSK, Sprak.ENGELSK])
def test_lang_kommer_fra_analysen(client, emma, utkast, sprak):
    utkast.analyse.sprak = sprak
    utkast.analyse.save()
    respons = send_pdf(client, emma, "Hei.")
    with les(respons) as pdf:
        assert pdf.doc.catalog["Lang"] == sprak.value.encode()
        assert pdf.metadata["Title"] == "Søknadsbrev"


@pytest.mark.parametrize(
    ("brevtekst", "melding", "felt"),
    [
        ("  \r\n ", meldinger.BREV_TOMT, ""),
        ("a" * (BREV_MAKS + 1), meldinger.BREV_FOR_LANGT, "a" * (BREV_MAKS + 1)),
    ],
)
def test_tom_eller_for_lang_tekst_gir_steg_4_med_feil(client, emma, utkast, brevtekst, melding, felt):
    respons = send_pdf(client, emma, brevtekst)
    assert respons.status_code == 200
    assert respons["Content-Type"].startswith("text/html")
    assert "Content-Disposition" not in respons
    html = respons.content.decode()
    assert f'<a href="#brevtekst">{melding}</a>' in feiloppsummering(html)
    assert innhold(html) == felt
    assert "Last ned PDF" in html


def test_kun_punkttegn_gir_tom_tekst_og_ingen_pdf(client, emma, forslag):
    respons = send_pdf(client, emma, "–\n- ")
    assert respons.status_code == 200
    assert "Content-Disposition" not in respons
    assert meldinger.BREV_TOMT in feiloppsummering(respons.content.decode())


@pytest.mark.parametrize("format_", ["docx", "", None])
def test_ukjent_format_gir_steg_4_med_feil(client, emma, utkast, format_):
    respons = send(client, emma, "Hei.", format_=format_)
    assert respons.status_code == 200
    assert "Content-Disposition" not in respons
    html = respons.content.decode()
    assert f'<a href="#format">{meldinger.FORMAT_UKJENT}</a>' in feiloppsummering(html)
    assert "aria-invalid" not in tekstfeltet(html).group(1)


# Ingen lagring og ingen KI (NFR-4, AD-10, AD-22)


def test_vellykket_pdf_eksport_lagrer_ingenting(client, emma, utkast, caplog, falsk_ki):
    klient = falsk_ki()
    caplog.set_level(logging.DEBUG)
    respons = send_pdf(client, emma, HEMMELIG)
    assert respons.status_code == 200
    assert respons["Content-Type"] == "application/pdf"
    assert "Hilsen Ærlig Øystein Ås, redigert" in tekst(respons)

    utkast.refresh_from_db()
    assert utkast.avsnitt == ["Første.", "Andre."]
    assert utkast.punkter == []
    okt = client.session
    lagret = " ".join(str(okt[nokkel]) for nokkel in okt.keys())
    assert "Øystein" not in lagret
    assert "messages" not in respons.cookies
    for bit in ("Øystein", "redigert", "🦊", "\\U0001f98a"):
        assert bit not in caplog.text
    assert klient.kall == []


def test_pdf_svaret_lagres_ikke_i_hurtigbufferen(client, emma, utkast):
    respons = send_pdf(client, emma, "Hei.")
    assert "no-store" in respons["Cache-Control"]

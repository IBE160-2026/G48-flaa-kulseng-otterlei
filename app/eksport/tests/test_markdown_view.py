"""FR-23, NFR-4, UX-DR29, AD-2, AD-10, AD-15, AD-20, AD-22: nedlastingen som Markdown (story 7.2).

`POST /resultat/brev/eksport/` (`eksport:brev`) tar imot tekstfeltet fra
steg 4 og svarer med en `.md`-fil i UTF-8. Fullt utkast gir avsnitt i
`soknadsbrev.md`, og kun forslag en punktliste i `brevforslag.md`, etter
`Brev.svarform`. Tom eller for lang tekst og ukjent format gir steg 4 på nytt
med status 200, feiloppsummeringen og teksten i feltet. Teksten lagres ikke
i `Brev`, i økten, i Django-meldinger eller i logger, og ingen KI kalles.
Testene lager `Brev`-radene selv (AD-17).
"""

import html as htmlmodul
import logging
import re

import pytest
from django.test import Client
from django.urls import reverse

from analyse.models import Analyse, Brev
from dokumenter.models import CV
from kjerne import meldinger
from kjerne.grenser import BREV_MAKS
from kjerne.valg import Svarform
from kontoer.models import Bruker

pytestmark = pytest.mark.django_db

URL = "/resultat/brev/eksport/"
HEMMELIG = "Hilsen Ærlig Øystein Ås, redigert"


def lag_bruker(epost: str = "emma@eksempel.no") -> Bruker:
    return Bruker.objects.create_user(epost, password="hemmelig1")


def lag_brev(bruker: Bruker, **felt) -> Brev:
    cv = CV.objects.create(bruker=bruker, filnavn="cv.txt", fil=b"CV", tekst="CV")
    return Brev.objects.create(analyse=Analyse.objects.create(cv=cv), **felt)


@pytest.fixture
def emma():
    return lag_bruker()


@pytest.fixture
def utkast(emma):
    return lag_brev(emma, svarform=Svarform.FULLT_UTKAST, avsnitt=["Første.", "Andre."])


@pytest.fixture
def forslag(emma):
    return lag_brev(emma, svarform=Svarform.KUN_FORSLAG, punkter=["Første.", "Andre."])


def send(client, bruker, brevtekst, format_="markdown"):
    client.force_login(bruker)
    data = {"brevtekst": brevtekst}
    if format_ is not None:
        data["format"] = format_
    return client.post(URL, data)


def tekstfeltet(html: str) -> re.Match:
    return re.search(r"<textarea([^>]*)>(.*?)</textarea>", html, flags=re.S)


def innhold(html: str) -> str:
    """Teksten i feltet slik nettleseren viser den (første linjeskift tas bort)."""
    rå = tekstfeltet(html).group(2)
    return htmlmodul.unescape(rå[1:] if rå.startswith("\n") else rå)


def feiloppsummering(html: str) -> str:
    return re.search(r'<div class="feiloppsummering".*?</div>', html, flags=re.S).group(0)


def test_adressen_heter_eksport_brev():
    assert reverse("eksport:brev") == URL


# Matrisen i spec-en


def test_fullt_utkast_gir_soknadsbrev_md_med_avsnitt(client, emma, utkast):
    respons = send(client, emma, "Hei,\r\n\r\nJeg søker.\n\n\nHilsen Ærlig Øystein Ås")
    assert respons.status_code == 200
    assert respons["Content-Type"] == "text/markdown; charset=utf-8"
    assert respons["Content-Disposition"] == 'attachment; filename="soknadsbrev.md"'
    assert respons.content == "Hei,\n\nJeg søker.\n\nHilsen Ærlig Øystein Ås\n".encode("utf-8")


def test_kun_forslag_gir_brevforslag_md_med_punktliste(client, emma, forslag):
    respons = send(client, emma, "– Nevn Python.\n- Nevn Git.\n\n– Spør om SQL?")
    assert respons.status_code == 200
    assert respons["Content-Disposition"] == 'attachment; filename="brevforslag.md"'
    innholdet = respons.content.decode("utf-8")
    assert innholdet == "- Nevn Python.\n- Nevn Git.\n- Spør om SQL?\n"
    assert "– " not in innholdet


def test_aeoa_er_utf_8_i_filen(client, emma, utkast):
    respons = send(client, emma, "Æ æ Ø ø Å å")
    assert respons.content == b"\xc3\x86 \xc3\xa6 \xc3\x98 \xc3\xb8 \xc3\x85 \xc3\xa5\n"


def test_svarformen_i_brevet_bestemmer_formatet_ikke_teksten(client, emma, utkast):
    # Fullt utkast med «– » foran linjene blir fortsatt avsnitt i soknadsbrev.md (AD-8).
    respons = send(client, emma, "– En.\n– To.")
    assert respons["Content-Disposition"] == 'attachment; filename="soknadsbrev.md"'
    assert respons.content.decode("utf-8") == "– En.  \n– To.\n"


@pytest.mark.parametrize("brevtekst", ["  \r\n ", "", "\t"])
def test_tom_tekst_gir_steg_4_med_feil_og_tomt_felt(client, emma, utkast, brevtekst):
    respons = send(client, emma, brevtekst)
    assert respons.status_code == 200
    assert respons["Content-Type"].startswith("text/html")
    html = respons.content.decode()
    assert "Noe må rettes" in feiloppsummering(html)
    assert f'<a href="#brevtekst">{meldinger.BREV_TOMT}</a>' in feiloppsummering(html)
    assert innhold(html) == ""
    assert "<title>Feil: Søknad – Søknadshjelpen</title>" in html


def test_kun_punkttegn_gir_tom_tekst_og_ingen_tom_fil(client, emma, forslag):
    respons = send(client, emma, "–\n- ")
    assert respons.status_code == 200
    assert "Content-Disposition" not in respons
    assert meldinger.BREV_TOMT in feiloppsummering(respons.content.decode())


def test_for_lang_tekst_gir_feil_og_teksten_star_i_feltet(client, emma, utkast):
    tekst = "a" * (BREV_MAKS + 1)
    respons = send(client, emma, f"  {tekst} ")
    assert respons.status_code == 200
    assert "Content-Disposition" not in respons
    html = respons.content.decode()
    assert meldinger.BREV_FOR_LANGT in feiloppsummering(html)
    assert innhold(html).strip() == tekst


def test_akkurat_maks_med_crlf_gir_fil(client, emma, utkast):
    # BREV_MAKS tegn når linjeskiftet telles som \n, men BREV_MAKS + 2 med \r\n.
    tekst = "a" * 10 + "\r\n\r\n" + "b" * (BREV_MAKS - 12)
    assert len(tekst.replace("\r\n", "\n")) == BREV_MAKS
    respons = send(client, emma, f"  {tekst}\r\n")
    assert respons.status_code == 200
    assert respons["Content-Disposition"] == 'attachment; filename="soknadsbrev.md"'
    assert respons.content.decode("utf-8") == "a" * 10 + "\n\n" + "b" * (BREV_MAKS - 12) + "\n"


@pytest.mark.parametrize(
    ("lag", "sti"),
    [
        (lambda bruker: None, "/cv/"),
        (lambda bruker: CV.objects.create(bruker=bruker, filnavn="cv.txt", fil=b"CV", tekst="CV"), "/analyse/"),
    ],
)
def test_uten_brev_sendes_brukeren_til_siste_steg(client, emma, lag, sti):
    lag(emma)
    respons = send(client, emma, "Hei.")
    assert respons.status_code == 302
    assert respons["Location"] == sti


def test_annen_brukers_brev_teller_ikke(client, emma):
    lag_brev(lag_bruker("jonas@eksempel.no"), avsnitt=["Jonas sitt brev."])
    respons = send(client, emma, "Hei.")
    assert respons.status_code == 302
    assert respons["Location"] == "/cv/"


def test_ikke_innlogget_sendes_til_logg_inn(client, utkast):
    respons = client.post(URL, {"brevtekst": "Hei.", "format": "markdown"})
    assert respons.status_code == 302
    # next går til steg 4, fordi eksporten bare tar POST og ville gitt 405 etter innloggingen.
    assert respons["Location"] == f"{reverse('kontoer:logg_inn')}?next=/resultat/brev/"


def test_get_gir_405(client, emma, utkast):
    client.force_login(emma)
    assert client.get(URL).status_code == 405


@pytest.mark.parametrize("format_", ["docx", "", None])
def test_ukjent_eller_manglende_format_gir_steg_4_med_feil(client, emma, utkast, format_):
    respons = send(client, emma, "Hei.", format_=format_)
    assert respons.status_code == 200
    assert "Content-Disposition" not in respons
    html = respons.content.decode()
    oppsummering = feiloppsummering(html)
    assert f'<a href="#format">{meldinger.FORMAT_UKJENT}</a>' in oppsummering
    assert "docx" not in oppsummering
    assert 'id="format"' in html
    # Teksten er gyldig og står fortsatt i feltet, uten feil ved feltet.
    assert innhold(html) == "Hei."
    assert "aria-invalid" not in tekstfeltet(html).group(1)


# Feil ved feltet (UX-DR29, AD-20)


def test_feilen_star_ved_feltet_med_aria_invalid(client, emma, utkast):
    html = send(client, emma, " ").content.decode()
    attributter = tekstfeltet(html).group(1)
    assert 'aria-invalid="true"' in attributter
    assert 'aria-describedby="brevtekst-hjelp brevtekst_error"' in attributter
    assert f'<div id="brevtekst_error"><p class="feltfeil">{meldinger.BREV_TOMT}</p></div>' in html


def test_steg_4_ved_feil_har_resten_av_siden(client, emma, forslag):
    html = send(client, emma, " ").content.decode()
    assert "Forslagene er klare" in html
    assert '<label for="brevtekst">Brevforslagene</label>' in html
    assert 'data-kopier="kopier-status"' in tekstfeltet(html).group(1)
    assert "Last ned Markdown" in html
    assert 'class="fremdrift-steg fremdrift-steg--aktivt" aria-current="step"' in html


def test_teksten_i_feltet_escapes_ved_feil(client, emma, utkast):
    tekst = "</textarea><script>x</script>" + "a" * BREV_MAKS
    html = send(client, emma, tekst).content.decode()
    assert "</textarea><script>" not in html
    assert innhold(html) == tekst


def test_meldingene_star_ordrett():
    assert meldinger.BREV_TOMT == "Skriv inn teksten før du laster ned."
    assert meldinger.BREV_FOR_LANGT == "Brevet kan ha maks 30 000 tegn."
    assert meldinger.FORMAT_UKJENT == "Velg et format å laste ned."


# Ingen lagring og ingen KI (NFR-4, AD-10, AD-22)


def test_vellykket_eksport_lagrer_ingenting(client, emma, utkast, caplog, falsk_ki):
    klient = falsk_ki()
    caplog.set_level(logging.DEBUG)
    respons = send(client, emma, HEMMELIG)
    assert respons.status_code == 200
    assert HEMMELIG in respons.content.decode("utf-8")

    utkast.refresh_from_db()
    assert utkast.avsnitt == ["Første.", "Andre."]
    assert utkast.punkter == []
    okt = client.session
    assert HEMMELIG not in " ".join(str(okt[nokkel]) for nokkel in okt.keys())
    assert "messages" not in respons.cookies
    assert HEMMELIG not in caplog.text
    assert klient.kall == []


def test_feil_i_eksporten_lagrer_ingenting(client, emma, utkast, caplog, falsk_ki):
    klient = falsk_ki()
    caplog.set_level(logging.DEBUG)
    tekst = HEMMELIG + "a" * BREV_MAKS
    respons = send(client, emma, tekst)
    assert respons.status_code == 200

    utkast.refresh_from_db()
    assert utkast.avsnitt == ["Første.", "Andre."]
    okt = client.session
    assert HEMMELIG not in " ".join(str(okt[nokkel]) for nokkel in okt.keys())
    assert "messages" not in respons.cookies
    assert HEMMELIG not in caplog.text
    assert klient.kall == []


def test_svaret_lagres_ikke_i_hurtigbufferen(client, emma, utkast):
    respons = send(client, emma, "Hei.")
    assert "no-store" in respons["Cache-Control"]


def test_post_uten_csrf_avvises(emma, utkast):
    client = Client(enforce_csrf_checks=True)
    client.force_login(emma)
    assert client.post(URL, {"brevtekst": "Hei.", "format": "markdown"}).status_code == 403

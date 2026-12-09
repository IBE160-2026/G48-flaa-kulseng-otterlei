"""FR-4, NFR-5, AD-8, AD-12, AD-20, UX-DR24, UX-DR30: «Lag nytt brev» i steg 4 (story 5.6).

Én test per rad i matrisen i spec-en for story 5.6: `<details>` «Vil du ha et
annet utkast?» med valgene fra det nåværende `Brev`, et nytt brev fra steg 4
der bare `brev` kalles og `Analyse` og `CVForbedring` står, KI-feil fra steg 4
og fra steg 3, ugyldig eller manglende `fra`, og at `<details>` vises også
etter en feil i eksporten. I tillegg: at skjemaet ligger utenfor
eksportskjemaet, og hele veien med eksempel A i testmodus.

Testene kjører i KI-modus (`TESTMODUS=False`), som i `test_lag_soknad.py`.
KI byttes bare med `falsk_ki` (AD-17).
"""

import re
from html import unescape

import pytest
from django.test import override_settings

from analyse.models import Analyse, Brev, CVForbedring
from analyse.tjenester import bruk_eksempelpar, kjor_analyse
from dokumenter.models import CV
from ki import modeller as ki_modeller
from ki.eksempelpar import hent_eksempelpar
from ki.port import KITidsavbrudd
from kjerne import meldinger
from kontoer.models import Bruker

pytestmark = pytest.mark.django_db

URL = "/resultat/brev/"
STEG3 = "/resultat/"
EKSPORT = "/resultat/brev/eksport/"
CV_TEKST = "Emma Haugen\n\nFerdigheter: Python og Excel"
ANNONSE = (
    "Vi søker en junior utvikler til teamet vårt i Molde. Du har erfaring med "
    "Python og SQL, og du liker å lære nye ting sammen med andre."
)

NYTT = ki_modeller.Brev(
    svarform="fullt_utkast",
    avsnitt=["Hei! Jeg vil gjerne jobbe hos dere.", "Jeg har brukt Python."],
    punkter=[],
)


@pytest.fixture(autouse=True)
def ki_modus():
    with override_settings(TESTMODUS=False):
        yield


@pytest.fixture
def emma():
    return Bruker.objects.create_user("emma@eksempel.no", "hemmelig1")


@pytest.fixture
def innlogget(client, emma):
    client.force_login(emma)
    return client


@pytest.fixture
def analyse(emma, falsk_ki):
    # «Analyser» kjører gap-analysen fra story 4.2 og forklaringen fra 4.6 (tom her).
    falsk_ki(
        svar={
            "gap_analyse": ki_modeller.GapAnalyse(krav=[]),
            "nokkelord_forklaring": ki_modeller.Forklaring(forklaring="Forklaring.", omformuleringer=[]),
        }
    )
    CV.objects.create(bruker=emma, filnavn="cv.txt", fil=b"CV", tekst=CV_TEKST)
    return kjor_analyse(emma, ANNONSE, "nb", [])


@pytest.fixture
def gammelt_brev(analyse):
    return Brev.objects.create(
        analyse=analyse,
        svarform="kun_forslag",
        tone="uformell",
        punkter=["Det gamle forslaget."],
    )


def lag_nytt_brev(client, tone="formell", svarform="fullt_utkast", fra="steg4"):
    data = {"tone": tone, "svarform": svarform}
    if fra is not None:
        data["fra"] = fra
    return client.post(URL, data)


def valgt(html: str, navn: str) -> list[str]:
    """Verdiene til radioknappene med `name=navn` som er valgt."""
    return re.findall(rf'<input type="radio" name="{navn}" value="([^"]+)"[^>]*\bchecked\b', html)


def feiloppsummering(html: str) -> str:
    funnet = re.search(r'<div class="feiloppsummering".*?</div>', html, flags=re.S)
    return unescape(funnet.group(0)) if funnet else ""


def detaljene(html: str) -> str | None:
    funnet = re.search(r'<details class="kort nytt-brev".*?</details>', html, flags=re.S)
    return funnet.group(0) if funnet else None


def tekstfeltet(html: str) -> str:
    return unescape(re.search(r"<textarea[^>]*>\n(.*?)</textarea>", html, flags=re.S).group(1))


# Steg 4 vises (UX-DR24, AD-8, AD-20, UX-DR30)


def test_steg_4_har_details_med_valgene_fra_brevet(innlogget, gammelt_brev):
    html = innlogget.get(URL).content.decode()
    detaljer = detaljene(html)
    assert detaljer is not None
    # Lukket som standard
    assert detaljer.startswith('<details class="kort nytt-brev">')
    assert "<summary>Vil du ha et annet utkast?</summary>" in detaljer
    assert '<form method="post" action="/resultat/brev/" novalidate>' in detaljer
    assert 'name="csrfmiddlewaretoken"' in detaljer
    assert '<input type="hidden" name="fra" value="steg4"' in detaljer
    assert "<legend>Svarform</legend>" in detaljer
    assert "<legend>Tone</legend>" in detaljer
    assert valgt(detaljer, "svarform") == ["kun_forslag"]
    assert valgt(detaljer, "tone") == ["uformell"]

    # Teksten rett over knappen, og knappen er en sekundærknapp med data-ki.
    advarsel = f'<p class="hjelpetekst nytt-brev-advarsel" id="nytt-brev-erstatter">{meldinger.NYTT_BREV_ERSTATTER}</p>'
    knapp = re.search(r"<button[^>]*>Lag nytt brev</button>", detaljer).group(0)
    assert unescape(detaljer).index(advarsel) < unescape(detaljer).index("Lag nytt brev</button>")
    assert re.search(r"</p>\s*<div class=\"knapperad\">\s*<button", detaljer)
    assert 'class="knapp knapp--sekundaer"' in knapp
    assert "data-ki" in knapp
    assert 'aria-describedby="nytt-brev-erstatter nytt-brev-ventetid"' in knapp
    assert '<p class="ventetid" id="nytt-brev-ventetid">Dette tar vanligvis 10–30 sekunder.</p>' in detaljer

    # Ingen feil før noe er sendt
    assert "Noe må rettes" not in html
    assert "<title>Søknad – Søknadshjelpen</title>" in html


def test_skjemaet_ligger_mellom_eksporten_og_start_ny_soknad_uten_nestede_skjemaer(innlogget, gammelt_brev):
    html = innlogget.get(URL).content.decode()
    detaljer = detaljene(html)
    start = html.index(detaljer)
    assert html.index("Last ned Markdown") < start
    assert start + len(detaljer) < html.index("Start ny søknad")
    # Eksportskjemaet er lukket før <details>, og <details> har ett skjema.
    assert html.rindex("</form>", 0, start) > html.index(f'action="{EKSPORT}"')
    assert detaljer.count("<form") == 1
    assert "<textarea" not in detaljer


def test_kortet_i_steg_3_sender_fra_steg3(innlogget, analyse):
    html = innlogget.get(STEG3).content.decode()
    assert '<input type="hidden" name="fra" value="steg3"' in html


# Nytt brev (FR-4, AD-8, UX-DR35)


def test_nytt_brev_erstatter_bare_brevet(innlogget, analyse, gammelt_brev, falsk_ki):
    cv_forbedring = CVForbedring.objects.create(analyse=analyse)
    klient = falsk_ki(svar={"brev": NYTT})

    respons = lag_nytt_brev(innlogget, tone="uformell", svarform="fullt_utkast")
    assert respons.status_code == 302
    assert respons["Location"] == URL
    assert innlogget.session["nytt_brev"] is True

    # Bare `brev` er kalt, ikke gap_analyse eller nokkelord_forklaring.
    assert [operasjon for operasjon, _ in klient.kall] == ["brev"]
    assert klient.kall[0][1]["innstillinger"].tone == "uformell"

    brev = Brev.objects.get()
    assert brev.pk != gammelt_brev.pk
    assert brev.tone == "uformell"
    assert brev.svarform == "fullt_utkast"
    assert brev.avsnitt == NYTT.avsnitt
    # Analysen og CV-forbedringen står.
    assert Analyse.objects.get().pk == analyse.pk
    assert CVForbedring.objects.get().pk == cv_forbedring.pk

    html = innlogget.get(URL).content.decode()
    assert "<h1>Utkastet er klart</h1>" in html
    assert "utkast-merke--nytt" in html
    assert tekstfeltet(html) == "\n\n".join(NYTT.avsnitt)
    assert valgt(detaljene(html), "tone") == ["uformell"]


# KI-feil (NFR-5, AD-8, AD-20, UX-DR29)


def test_ki_feil_fra_steg_4_viser_steg_4_med_det_gamle_brevet(innlogget, gammelt_brev, falsk_ki):
    falsk_ki(feil=KITidsavbrudd())

    respons = lag_nytt_brev(innlogget, tone="formell", svarform="fullt_utkast")
    assert respons.status_code == 200
    html = respons.content.decode()
    assert "<title>Feil: Søknad – Søknadshjelpen</title>" in html
    assert f"<li>{meldinger.KI_FEILET}</li>" in feiloppsummering(html)
    assert "<h1>Forslagene er klare</h1>" in html
    assert tekstfeltet(html) == "– Det gamle forslaget."
    # Valgene står som brukeren valgte dem, og <details> er åpent.
    detaljer = detaljene(html)
    assert detaljer.startswith('<details class="kort nytt-brev" open>')
    assert valgt(detaljer, "svarform") == ["fullt_utkast"]
    assert valgt(detaljer, "tone") == ["formell"]
    assert '<input type="hidden" name="fra" value="steg4"' in detaljer

    brev = Brev.objects.get()
    assert brev.pk == gammelt_brev.pk
    assert brev.punkter == ["Det gamle forslaget."]
    assert brev.tone == "uformell"
    assert "nytt_brev" not in innlogget.session


def test_ugyldig_valg_fra_steg_4_viser_steg_4_med_melding_ved_feltet(innlogget, gammelt_brev, falsk_ki):
    klient = falsk_ki(svar={"brev": NYTT})
    respons = lag_nytt_brev(innlogget, tone="sint")
    assert respons.status_code == 200
    html = respons.content.decode()
    assert '<li><a href="#id_tone">' in feiloppsummering(html)
    detaljer = detaljene(html)
    assert detaljer.startswith('<details class="kort nytt-brev" open>')
    assert '<fieldset class="valg" id="id_tone" tabindex="-1" aria-describedby="id_tone_error">' in detaljer
    assert klient.kall == []
    assert Brev.objects.get().pk == gammelt_brev.pk


def test_ki_feil_fra_steg_3_viser_steg_3(innlogget, gammelt_brev, falsk_ki):
    falsk_ki(feil=KITidsavbrudd())

    respons = lag_nytt_brev(innlogget, tone="formell", svarform="fullt_utkast", fra="steg3")
    assert respons.status_code == 200
    html = respons.content.decode()
    assert "<title>Feil: Steg 3 av 4" in html
    assert f"<li>{meldinger.KI_FEILET}</li>" in feiloppsummering(html)
    assert "Slik matcher CV-en annonsen" in html
    assert detaljene(html) is None
    assert valgt(html, "svarform") == ["fullt_utkast"]
    assert valgt(html, "tone") == ["formell"]
    assert '<input type="hidden" name="fra" value="steg3"' in html

    assert Brev.objects.get().pk == gammelt_brev.pk
    assert "nytt_brev" not in innlogget.session


@pytest.mark.parametrize(
    ("tone", "feil"), [("sint", None), ("formell", KITidsavbrudd())], ids=["ugyldig_valg", "ki_feil"]
)
def test_feil_fra_steg_4_uten_brev_sender_til_steg_3(innlogget, analyse, falsk_ki, tone, feil):
    # Uten `Brev` (for eksempel slettet i en annen fane) finnes ikke steg 4,
    # så brukeren sendes til det siste steget som kan nås (AD-22).
    klient = falsk_ki(feil=feil) if feil else falsk_ki(svar={"brev": NYTT})
    respons = lag_nytt_brev(innlogget, tone=tone)
    assert respons.status_code == 302
    assert respons["Location"] == STEG3
    if feil is None:
        assert klient.kall == []
    assert not Brev.objects.exists()


# Ugyldig `fra` (spec-en for story 5.6)


@pytest.mark.parametrize("fra", ["steg9", "", None], ids=["steg9", "tom", "uten"])
def test_ugyldig_fra_gir_400_uten_ki_kall(innlogget, gammelt_brev, falsk_ki, fra):
    klient = falsk_ki(svar={"brev": NYTT})
    respons = lag_nytt_brev(innlogget, fra=fra)
    assert respons.status_code == 400
    assert klient.kall == []
    assert Brev.objects.get().pk == gammelt_brev.pk
    assert "nytt_brev" not in innlogget.session


# Eksportfeil (story 7.2)


def test_eksportfeil_viser_fortsatt_details(innlogget, gammelt_brev):
    respons = innlogget.post(EKSPORT, {"brevtekst": "", "format": "markdown"})
    assert respons.status_code == 200
    html = respons.content.decode()
    assert meldinger.BREV_TOMT in feiloppsummering(html)
    detaljer = detaljene(html)
    assert detaljer is not None
    # Lukket, fordi feilen gjelder eksporten, og valgene er fra brevet.
    assert detaljer.startswith('<details class="kort nytt-brev">')
    assert valgt(detaljer, "svarform") == ["kun_forslag"]
    assert valgt(detaljer, "tone") == ["uformell"]


# Akseptansekriteriet: eksempel A i testmodus


@override_settings(TESTMODUS=True)
def test_eksempel_a_kun_forslag_fra_steg_4(innlogget, emma):
    bruk_eksempelpar(emma, "A")
    annonse = hent_eksempelpar("A").annonse.strip()
    innlogget.post("/analyse/", {"annonse": annonse, "sprak": "nb", "onskede_nokkelord": ""})
    assert lag_nytt_brev(innlogget, fra="steg3")["Location"] == URL
    assert "<h1>Utkastet er klart</h1>" in innlogget.get(URL).content.decode()

    respons = lag_nytt_brev(innlogget, svarform="kun_forslag")
    assert respons.status_code == 302
    assert respons["Location"] == URL
    assert Brev.objects.get().svarform == "kun_forslag"
    html = innlogget.get(URL).content.decode()
    assert "<h1>Forslagene er klare</h1>" in html
    assert valgt(detaljene(html), "svarform") == ["kun_forslag"]

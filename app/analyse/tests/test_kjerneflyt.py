"""SM-1, SM-10, NFR-1, NFR-2, FR-9 – FR-11, AD-6, AD-17: kjerneflyten fra start til slutt i testmodus (story 5.8).

Én test per rad i matrisen i spec-en for story 5.8: flyten med opplasting av
`A/cv.pdf`, flyten med eksempelknappen A i steg 1, og Claude-vakten. Testene
går gjennom flyten slik sensor gjør i nettleseren: registrere, logge ut og
inn, CV i steg 1, «Bruk denne og gå videre», annonsen i steg 2,
«Analyser» og «Lag søknad» med fullt utkast og formell tone.

Testklienten sjekker CSRF (`enforce_csrf_checks=True`), og hver `POST` sender
nøkkelen fra skjemaet på siden, så et skjema uten `{% csrf_token %}` gir
feil her og ikke bare 403 i nettleseren.

Testene bruker bare URL-ene med feltene malene sender, og de ekte tjenestene
med `TestmodusKlient` og de lagrede svarene. De bruker ikke `falsk_ki`,
`force_login` eller `bruk_eksempelpar`. Forventede verdier leses fra
eksempelparet med `ki.eksempelpar` (AD-17). `ki.ClaudeKlient` er byttet med
en vakt som får testen til å feile hvis den brukes, i tillegg til
`pytest-socket`.

Steg 3 sjekkes også for gap-analysen (story 4.2, FR-5, issue #167): KI-varselet,
kortet «Krav i annonsen» med «2 av 4 krav dekket», og kravene i rekkefølgen
og med begrunnelsen fra `A/svar/gap_analyse__nb.json`. Kravene som matcher og
mangler, er de samme som i fasiten.
"""

import json
import re
from html import unescape

import pytest
from django.test import Client, override_settings

import ki
from ki.eksempelpar import hent_eksempelpar, svarfil
from kjerne import meldinger

pytestmark = pytest.mark.django_db

EMAIL = "emma.haugen@eksempel.no"
PASSORD = "hemmelig123"
PAR = "A"


@pytest.fixture(autouse=True)
def testmodus():
    with override_settings(TESTMODUS=True):
        yield


@pytest.fixture(autouse=True)
def claude_vakt(monkeypatch):
    """Bytter `ki.ClaudeKlient` med en vakt som stopper testen (AD-17).

    `ki.hent_klient()` slår opp `ClaudeKlient` i modulen, så byttet virker
    der. `pytest.fail` er ikke en `Exception`, så appen kan ikke fange den.
    Listen husker forsøkene, så testene kan sjekke at den er tom til slutt.
    """
    forsok = []

    def vakt(*args, **kwargs):
        forsok.append((args, kwargs))
        pytest.fail("Kjerneflyten prøvde å bruke ClaudeKlient i testmodus.")

    monkeypatch.setattr(ki, "ClaudeKlient", vakt)
    return forsok


# Hjelpere for HTML-en


def skjemaet(html: str, apning: str) -> str:
    """Skjemaet på siden som starter med taggen `apning` (et regulært uttrykk)."""
    treff = re.search(rf"{apning}.*?</form>", html, flags=re.S)
    assert treff, f"Fant ikke skjemaet {apning}"
    return treff.group(0)


def med_action(action: str) -> str:
    return rf'<form [^>]*action="{re.escape(action)}"[^>]*>'


def csrf(skjema: str) -> str:
    """CSRF-nøkkelen i skjemaet, som nettleseren sender med."""
    treff = re.search(r'<input type="hidden" name="csrfmiddlewaretoken" value="([^"]+)"', skjema)
    assert treff, "Skjemaet har ikke {% csrf_token %}"
    return treff.group(1)


def tekst_i_feltet(html: str, navn: str) -> str:
    """Teksten i tekstfeltet `navn` slik nettleseren viser og sender den."""
    treff = re.search(rf'<textarea[^>]*name="{navn}"[^>]*>(.*?)</textarea>', html, flags=re.S)
    assert treff, f"Fant ikke tekstfeltet {navn}"
    return unescape(treff.group(1)).removeprefix("\n")


def brikker(html: str, mangler: bool) -> list[str]:
    klasse = "brikke brikke--mangler" if mangler else "brikke"
    return [unescape(ord_) for ord_ in re.findall(rf'<li class="{klasse}">(.*?)</li>', html)]


def kortet(html: str) -> str | None:
    funnet = re.search(r'<form method="post" action="/resultat/brev/".*?</form>', html, flags=re.S)
    return funnet.group(0) if funnet else None


def valgt(html: str, navn: str) -> list[str]:
    return re.findall(rf'<input type="radio" name="{navn}" value="([^"]+)"[^>]*\bchecked\b', html)


def skjult(html: str, navn: str) -> str:
    treff = re.search(rf'<input type="hidden" name="{navn}" value="([^"]*)"', html)
    assert treff, f"Fant ikke det skjulte feltet {navn}"
    return treff.group(1)


def kravrader(html: str) -> list[tuple[str, str]]:
    """(krav, status) for hver rad i kravlista, i rekkefølgen på siden.

    Kopiert fra `test_gap_analyse.py`, fordi testfilene ikke importerer fra
    hverandre.
    """
    rader = re.findall(
        r'<li class="kravrad kravrad--(\w+)">.*?<p class="kravrad-krav">(.*?) <span',
        html,
        flags=re.S,
    )
    return [(unescape(krav), status) for status, krav in rader]


def begrunnelser(html: str) -> list[str]:
    """Begrunnelsen under hver rad i kravlista, i rekkefølgen på siden."""
    return [
        unescape(tekst)
        for tekst in re.findall(r'<p class="kravrad-begrunnelse">(.*?)</p>', html, flags=re.S)
    ]


def uten_fr11(html: str, steg: str) -> None:
    """Steget har ikke FR-11-meldingen. Ellers traff ikke hashen eksempelpar A (AD-6)."""
    assert meldinger.IKKE_I_TESTMODUS not in unescape(html), (
        f"{steg} viser FR-11-meldingen: CV-teksten og annonsen ga ikke hashen til "
        f"eksempelpar {PAR}, så testmodus fant ikke de lagrede svarene."
    )


# Stegene i flyten. Hver POST sender CSRF-nøkkelen fra skjemaet på siden.


@pytest.fixture
def nettleser():
    """Testklient som sjekker CSRF, som nettleseren (Django slår det ellers av i testene)."""
    return Client(enforce_csrf_checks=True)


def registrer_logg_ut_og_inn(client) -> None:
    skjema = skjemaet(client.get("/registrer/").content.decode(), med_action("/registrer/"))
    respons = client.post(
        "/registrer/",
        {
            "csrfmiddlewaretoken": csrf(skjema),
            "email": EMAIL,
            "passord": PASSORD,
            "personvern": "on",
        },
    )
    assert respons.status_code == 302, "Registreringen ble ikke godtatt"
    assert respons["Location"] == "/"
    assert client.get("/")["Location"] == "/cv/"

    # «Logg ut» i topplinjen
    skjema = skjemaet(client.get("/cv/").content.decode(), med_action("/logg-ut/"))
    respons = client.post("/logg-ut/", {"csrfmiddlewaretoken": csrf(skjema)})
    assert respons["Location"] == "/logg-inn/"
    assert client.get("/")["Location"] == "/logg-inn/?next=/"

    skjema = skjemaet(client.get("/logg-inn/").content.decode(), med_action("/logg-inn/"))
    respons = client.post(
        "/logg-inn/",
        {"csrfmiddlewaretoken": csrf(skjema), "username": EMAIL, "password": PASSORD},
    )
    assert respons.status_code == 302, "Innloggingen ble ikke godtatt"
    assert respons["Location"] == "/"
    assert client.get("/")["Location"] == "/cv/"


def bruk_teksten_i_steg_1(client) -> None:
    """«Bruk denne og gå videre» med teksten fra feltet uendret."""
    html = client.get("/cv/").content.decode()
    assert "<h1>Vil du bruke cv.pdf?</h1>" in html
    skjema = skjemaet(html, med_action("/cv/tekst/"))
    respons = client.post(
        "/cv/tekst/", {"csrfmiddlewaretoken": csrf(skjema), "tekst": tekst_i_feltet(skjema, "tekst")}
    )
    assert respons.status_code == 302
    assert respons["Location"] == "/analyse/"


def analyser(client, annonse: str) -> None:
    """«Analyser» i steg 2 med språket som er valgt på forhånd (Norsk)."""
    skjema = skjemaet(client.get("/analyse/").content.decode(), med_action("/analyse/"))
    sprak = valgt(skjema, "sprak")
    assert sprak == ["nb"], "«Norsk» er ikke valgt på forhånd i steg 2"
    respons = client.post(
        "/analyse/",
        {
            "csrfmiddlewaretoken": csrf(skjema),
            "annonse": annonse,
            "sprak": sprak[0],
            "onskede_nokkelord": "",
        },
    )
    assert respons.status_code == 302, "«Analyser» ble ikke godtatt i steg 2"
    assert respons["Location"] == "/resultat/"


def sjekk_gap_analyse(html: str) -> None:
    """Kortet «Krav i annonsen» mot den lagrede svarfila og fasiten (FR-5, issue #167)."""
    # «N av M krav dekket» står bare i kortet med gap-analysen, ikke i kortet
    # med FR-11-meldingen, som har samme overskrift.
    assert '<p class="krav-dekket">' in html, (
        "Steg 3 har ikke kortet «Krav i annonsen» med gap-analysen fra den lagrede "
        f"svarfila for eksempelpar {PAR} (story 4.2)."
    )
    tekst = unescape(html)
    assert meldinger.KI_VARSEL in tekst and tekst.index(meldinger.KI_VARSEL) < tekst.index(
        'id="krav-tittel"'
    ), "Steg 3 har ikke KI-varselet over gap-analysen"

    fil = svarfil(PAR, "gap_analyse", sprak="nb")
    krav = json.loads(fil.read_text(encoding="utf-8"))["svar"]["krav"]
    # Stabil sortering med de som matcher først, som på siden (UX-DR16).
    krav = sorted(krav, key=lambda k: k["status"] != "matcher")
    dekket = sum(1 for k in krav if k["status"] == "matcher")
    forventet = meldinger.KRAV_DEKKET.format(dekket=dekket, totalt=len(krav))
    assert f'<p class="krav-dekket">{forventet}</p>' in html  # 2 av 4 krav dekket
    # Python og Git (Matcher), så SQL og Førerkort klasse B (Mangler)
    rader = kravrader(html)
    assert rader == [(k["krav"], k["status"]) for k in krav]
    assert begrunnelser(html) == [k["begrunnelse"] for k in krav]

    fasit = hent_eksempelpar(PAR).fasit
    assert sorted(k for k, status in rader if status == "matcher") == sorted(
        k.krav for k in fasit.krav_matcher
    )
    assert sorted(k for k, status in rader if status == "mangler") == sorted(
        k.krav for k in fasit.krav_mangler
    )


def sjekk_steg_3_og_lag_soknad(client) -> None:
    """Steg 3 mot svarfila og fasiten, og «Lag søknad» med valgene i kortet."""
    fasit = hent_eksempelpar(PAR).fasit.nokkelord
    html = client.get("/resultat/").content.decode()
    uten_fr11(html, "Steg 3")
    assert "<h1>Slik matcher CV-en annonsen</h1>" in html
    sjekk_gap_analyse(html)
    assert "Finnes i CV-en" in html and "Mangler i CV-en" in html
    # Sorterte lister, så en brikke som står to ganger, gir feil.
    assert sorted(brikker(html, mangler=False)) == sorted(fasit.funnet)  # Git og Python
    assert sorted(brikker(html, mangler=True)) == sorted(fasit.mangler)  # SQL og førerkort klasse B

    kort = kortet(html)
    assert kort is not None, (
        "Steg 3 har ikke kortet «Lag søknad»: CV-teksten traff ikke eksempelpar "
        f"{PAR}, så testmodus skjuler kortet (FR-11)."
    )
    assert valgt(kort, "svarform") == ["fullt_utkast"]
    assert valgt(kort, "tone") == ["formell"]
    data = {
        "csrfmiddlewaretoken": csrf(kort),
        "svarform": "fullt_utkast",
        "tone": "formell",
        "fra": skjult(kort, "fra"),
    }

    respons = client.post("/resultat/brev/", data)
    if respons.status_code != 302:
        uten_fr11(respons.content.decode(), "Steg 3 etter «Lag søknad»")
    assert respons.status_code == 302, "«Lag søknad» ga ikke noe brev"
    assert respons["Location"] == "/resultat/brev/"


def sjekk_steg_4(client) -> None:
    """Steg 4 viser brevet fra den lagrede svarfila (SM-1)."""
    fil = svarfil(PAR, "brev", sprak="nb", tone="formell", svarform="fullt_utkast")
    avsnitt = json.loads(fil.read_text(encoding="utf-8"))["svar"]["avsnitt"]
    forventet = "\n\n".join(ledd.strip() for ledd in avsnitt)

    respons = client.get("/resultat/brev/")
    assert respons.status_code == 200
    html = respons.content.decode()
    uten_fr11(html, "Steg 4")
    assert "<h1>Utkastet er klart</h1>" in html
    assert meldinger.KI_VARSEL in unescape(html)
    assert tekst_i_feltet(html, "brevtekst") == forventet


# Matrisen


def test_flyten_med_opplasting(nettleser, claude_vakt):
    registrer_logg_ut_og_inn(nettleser)

    eksempel = hent_eksempelpar(PAR)
    assert eksempel.cv_fil.name == "cv.pdf"
    skjema = skjemaet(
        nettleser.get("/cv/").content.decode(), r'<form [^>]*enctype="multipart/form-data"[^>]*>'
    )
    with eksempel.cv_fil.open("rb") as fil:
        respons = nettleser.post("/cv/", {"csrfmiddlewaretoken": csrf(skjema), "fil": fil})
    assert respons.status_code == 302, "Opplastingen av cv.pdf ble ikke godtatt"
    assert respons["Location"] == "/cv/"
    bruk_teksten_i_steg_1(nettleser)

    analyser(nettleser, eksempel.annonse)
    sjekk_steg_3_og_lag_soknad(nettleser)
    sjekk_steg_4(nettleser)
    assert claude_vakt == []


def test_flyten_med_eksempelknappen(nettleser, claude_vakt):
    registrer_logg_ut_og_inn(nettleser)

    skjema = skjemaet(nettleser.get("/cv/").content.decode(), r'<form method="post" class="eksempler"')
    assert 'formaction="/eksempel/A/"' in skjema, "Steg 1 har ikke eksempelknappen A"
    respons = nettleser.post("/eksempel/A/", {"csrfmiddlewaretoken": csrf(skjema)})
    assert respons.status_code == 302
    assert respons["Location"] == "/cv/"
    bruk_teksten_i_steg_1(nettleser)

    # Annonsen til eksempel A står allerede i steg 2 (SM-10).
    annonse = tekst_i_feltet(nettleser.get("/analyse/").content.decode(), "annonse")
    assert annonse == hent_eksempelpar(PAR).annonse.strip()

    analyser(nettleser, annonse)
    sjekk_steg_3_og_lag_soknad(nettleser)
    sjekk_steg_4(nettleser)
    assert claude_vakt == []


@override_settings(TESTMODUS=False)
def test_claude_vakten_stopper_testen(claude_vakt):
    # I KI-modus gir hent_klient() ClaudeKlient. Vakten skal da stoppe testen.
    with pytest.raises(pytest.fail.Exception, match="ClaudeKlient"):
        ki.hent_klient()
    assert len(claude_vakt) == 1

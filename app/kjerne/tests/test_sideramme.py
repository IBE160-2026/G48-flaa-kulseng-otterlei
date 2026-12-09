"""FR-9, NFR-7, NFR-8, UX-DR2 – UX-DR7, UX-DR29, UX-DR30, AD-14, AD-15: siderammen.

Testmodus-banneret, <title> med «Feil: », feiloppsummeringen, meldingene,
fremdriftslinjen i base.html, feltmarkeringen i felles/felt.html og at alle
maldelene kan vises for en bruker som ikke er logget inn.
"""

import re

import pytest
from django import forms
from django.contrib.auth.models import AnonymousUser
from django.template.loader import render_to_string
from django.test import RequestFactory, override_settings
from django.urls import reverse

from tests.underprosess import APP_DIR

BANNER = "Testmodus: appen bruker lagrede KI-svar. Prøv eksempel A, B eller C i steg 1."

MALDELER = {
    "topplinje": {},
    "testmodus_banner": {},
    "fremdriftslinje": {"aktivt_steg": 2, "siste_steg": 3},
    "knapperad": {"hovedknapp": "Analyser", "tilbake_url": "/cv/", "ki": True},
    "feiloppsummering": {},  # skjema med feil legges til i testen
    "felt": {},  # felt fra et skjema med feil legges til i testen
    "meldinger": {"messages": ["Du ble logget ut. Logg inn igjen."]},
    "ki_varsel": {},
    "ki_merke": {},
    "bekreftelse": {
        "tekst": "Analysen og utkastet slettes. CV-en beholdes.",
        "knapp": "Start ny søknad",
        "fare": False,
        "avbryt_url": "/resultat/brev/",
    },
}


class SkjemaMedFeil(forms.Form):
    annonse = forms.CharField(label="Stillingsannonse")
    sprak = forms.CharField(label="Språk", required=False)

    def clean(self):
        raise forms.ValidationError("Vi fikk ikke svar fra KI-tjenesten.")


def tekst(html: str) -> str:
    """Teksten i HTML-en uten tagger og med enkle mellomrom."""
    return " ".join(re.sub(r"<[^>]+>", " ", html).split())


def tittel(html: str) -> str:
    return re.search(r"<title>(.*?)</title>", html, flags=re.S).group(1)


@pytest.fixture
def foresporsel():
    """En forespørsel fra en bruker som ikke er logget inn."""
    request = RequestFactory().get("/")
    request.user = AnonymousUser()
    return request


def vis(mal: str, foresporsel, **context) -> str:
    return render_to_string(mal, context, request=foresporsel)


def test_banneret_vises_i_testmodus(foresporsel):
    html = vis("base.html", foresporsel)
    header = re.search(r"<header>(.*?)</header>", html, flags=re.S).group(1)
    assert BANNER in tekst(header)
    # Banneret står øverst i <header>, over topplinjen.
    assert header.index("testmodus-banner") < header.index("topplinje")


@override_settings(TESTMODUS=False)
def test_banneret_vises_ikke_i_ki_modus(foresporsel):
    html = vis("base.html", foresporsel)
    assert "Testmodus" not in html
    assert "testmodus-banner" not in html


def test_landemerkene_i_riktig_rekkefolge(foresporsel):
    html = vis("base.html", foresporsel, aktivt_steg=1, siste_steg=1)
    rekkefolge = [
        html.index('<html lang="nb">'),
        html.index('<a class="hopp-lenke" href="#innhold">Hopp til innhold</a>'),
        html.index("<header>"),
        html.index('aria-label="Fremdrift"'),
        html.index('<main id="innhold"'),
    ]
    assert rekkefolge == sorted(rekkefolge)
    assert '<meta name="viewport" content="width=device-width, initial-scale=1">' in html


def test_ingen_fremdriftslinje_uten_aktivt_steg(foresporsel):
    html = vis("base.html", foresporsel)
    assert 'aria-label="Fremdrift"' not in html
    assert "<nav" not in html


def test_stegsider_merkes_for_fokus_til_h1(foresporsel):
    # skjema.js flytter fokus til h1 bare på stegsider (<main data-steg>).
    steg = vis("base.html", foresporsel, aktivt_steg=2, siste_steg=2)
    assert '<main id="innhold" class="midtkolonne" data-steg="2">' in steg
    annen = vis("base.html", foresporsel)
    assert '<main id="innhold" class="midtkolonne">' in annen
    assert "data-steg" not in annen


def test_statusomradet_finnes_fra_start(foresporsel):
    html = vis("base.html", foresporsel)
    assert '<div id="statusmelding" class="skjult" aria-live="polite"></div>' in html


def test_skjema_js_lastes_med_defer(foresporsel):
    html = vis("base.html", foresporsel)
    assert '<script src="/static/js/skjema.js" defer></script>' in html
    assert '<link rel="stylesheet" href="/static/css/tokens.css">' in html
    assert '<link rel="stylesheet" href="/static/css/komponenter.css">' in html


def test_skjema_med_feil_gir_feil_i_tittelen_og_oppsummering(foresporsel):
    skjema = SkjemaMedFeil(data={"annonse": "", "sprak": "nb"})
    html = vis("base.html", foresporsel, skjema=skjema)

    assert tittel(html).startswith("Feil: ")
    main = re.search(r"<main[^>]*>(.*?)</main>", html, flags=re.S).group(1)
    oppsummering = re.search(
        r'<div class="feiloppsummering".*?</div>', main, flags=re.S
    ).group(0)
    assert main.lstrip().startswith('<div class="feiloppsummering"')
    assert 'role="region" tabindex="-1"' in oppsummering
    assert "Noe må rettes" in oppsummering
    # Feilen på feltet lenker til feltet, feilen uten felt står som tekst.
    assert re.search(r'<a href="#id_annonse">[^<]+</a>', oppsummering)
    assert "<li>Vi fikk ikke svar fra KI-tjenesten.</li>" in oppsummering
    assert 'href="#id_sprak"' not in oppsummering


class GyldigSkjema(forms.Form):
    annonse = forms.CharField()


@pytest.mark.parametrize(
    "lag_skjema",
    [None, SkjemaMedFeil, lambda: GyldigSkjema(data={"annonse": "Utvikler"})],
    ids=["uten-skjema", "ubundet-skjema", "gyldig-skjema"],
)
def test_uten_feil_ingen_feil_i_tittelen(foresporsel, lag_skjema):
    context = {} if lag_skjema is None else {"skjema": lag_skjema()}
    html = vis("base.html", foresporsel, **context)
    assert tittel(html) == "Søknadshjelpen"
    assert "feiloppsummering" not in html
    assert "Noe må rettes" not in html


@pytest.mark.parametrize("navn", sorted(MALDELER))
def test_maldelene_vises_for_bruker_som_ikke_er_logget_inn(foresporsel, navn):
    context = dict(MALDELER[navn])
    if navn == "feiloppsummering":
        context["skjema"] = SkjemaMedFeil(data={})
    if navn == "felt":
        context["felt"] = SkjemaMedFeil(data={})["annonse"]
    html = vis(f"felles/{navn}.html", foresporsel, **context)
    assert tekst(html)


def test_alle_maldelene_finnes():
    filer = {sti.stem for sti in (APP_DIR / "templates" / "felles").glob("*.html")}
    assert filer == set(MALDELER)


@override_settings(TESTMODUS=False)
def test_knapperad_med_ki_knapp(foresporsel):
    html = vis("felles/knapperad.html", foresporsel, **MALDELER["knapperad"])
    assert '<a class="knapp knapp--sekundaer" href="/cv/">Tilbake</a>' in html
    assert re.search(r'<button type="submit" class="knapp knapp--hoved" data-ki[ >]', html)
    assert 'aria-describedby="ki-ventetid"' in html
    assert '<p class="ventetid" id="ki-ventetid">Dette tar vanligvis 10–30 sekunder.</p>' in html


@override_settings(TESTMODUS=False)
def test_to_knapperader_med_ki_far_ulike_id(foresporsel):
    html = vis(
        "felles/knapperad.html", foresporsel, hovedknapp="Vis forslag til CV-en", ki=True,
        ventetid_id="ventetid-cv-forslag",
    )
    assert 'aria-describedby="ventetid-cv-forslag"' in html
    assert 'id="ventetid-cv-forslag"' in html
    assert "ki-ventetid" not in html


@override_settings(TESTMODUS=True)
def test_knapperad_med_ki_uten_ventetid_i_testmodus(foresporsel):
    # De lagrede svarene kommer med en gang (gjennomgangen av PR #154).
    html = vis("felles/knapperad.html", foresporsel, **MALDELER["knapperad"])
    assert re.search(r'<button type="submit" class="knapp knapp--hoved" data-ki>', html)
    assert "ventetid" not in html


def test_knapperad_uten_ki_og_uten_tilbake(foresporsel):
    html = vis("felles/knapperad.html", foresporsel, hovedknapp="Neste")
    assert "data-ki" not in html
    assert "Tilbake" not in html
    assert "10–30 sekunder" not in html
    assert ">Neste</button>" in html


def test_bekreftelse_med_fareknapp(foresporsel):
    html = vis(
        "felles/bekreftelse.html",
        foresporsel,
        tekst="Er du sikker? Dette kan ikke angres.",
        knapp="Slett konto",
        fare=True,
        avbryt_url="/min-konto/",
    )
    assert '<form method="post" class="bekreftelse" data-en-gang>' in html
    assert 'name="csrfmiddlewaretoken"' in html
    assert 'class="knapp knapp--fare">Slett konto</button>' in html
    assert '<a class="knapp knapp--sekundaer" href="/min-konto/">Avbryt</a>' in html


def test_ki_merke_og_ki_varsel(foresporsel):
    assert tekst(vis("felles/ki_merke.html", foresporsel)) == "Laget av KI"
    assert tekst(vis("felles/ki_merke.html", foresporsel, telt_automatisk=True)) == "Telt automatisk"
    assert "KI kan gjøre feil – les gjennom før du sender." in vis(
        "felles/ki_varsel.html", foresporsel
    )


# Den enkle startsiden fra story 0.3 er erstattet av `/` i analyse/ (story
# 2.2), som krever innlogging. Siderammen sjekkes derfor på personvernsiden,
# som er åpen for alle.


def test_siderammen_pa_en_apen_side(client):
    svar = client.get(reverse("kontoer:personvern"))
    assert svar.status_code == 200
    assert "base.html" in [t.name for t in svar.templates]
    html = svar.content.decode("utf-8")

    assert '<html lang="nb">' in html
    assert html.count("<h1") == 1
    assert "Hopp til innhold" in html
    assert BANNER in tekst(html)
    assert tittel(html) == "Personvern – Søknadshjelpen"


@override_settings(TESTMODUS=False)
def test_apen_side_i_ki_modus_uten_banner(client):
    html = client.get(reverse("kontoer:personvern")).content.decode("utf-8")
    assert "Testmodus" not in html


def test_felt_med_hjelpetekst_og_feil(foresporsel):
    class Skjema(forms.Form):
        passord = forms.CharField(label="Passord", help_text="Minst 8 tegn.")

    html = vis("felles/felt.html", foresporsel, felt=Skjema(data={})["passord"])
    assert '<label for="id_passord">Passord</label>' in html
    assert '<p class="hjelpetekst" id="id_passord_helptext">Minst 8 tegn.</p>' in html
    assert '<div id="id_passord_error"><p class="feltfeil">' in html
    tag = re.search(r"<input[^>]*>", html).group(0)
    assert 'aria-invalid="true"' in tag
    assert re.search(r'aria-describedby="[^"]*\bid_passord_error\b', tag)


def test_felt_uten_hjelpetekst_og_feil(foresporsel):
    class Skjema(forms.Form):
        epost = forms.EmailField(label="E-post")

    html = vis("felles/felt.html", foresporsel, felt=Skjema()["epost"])
    assert "hjelpetekst" not in html
    assert "_error" not in html


def test_meldinger_vises_under_feiloppsummeringen(foresporsel):
    html = vis(
        "base.html", foresporsel, skjema=SkjemaMedFeil(data={}), messages=["Kontoen din er slettet."]
    )
    main = re.search(r"<main[^>]*>(.*?)</main>", html, flags=re.S).group(1)
    assert '<div class="melding" role="status">' in main
    assert "<p>Kontoen din er slettet.</p>" in main
    assert main.index("feiloppsummering") < main.index('class="melding"')


def test_ingen_meldinger_ingen_statusboks(foresporsel):
    assert 'class="melding"' not in vis("base.html", foresporsel)

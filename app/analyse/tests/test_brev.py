"""FR-6, FR-7, FR-14, NFR-4, NFR-7, UX-DR7, UX-DR15, UX-DR20, UX-DR21, UX-DR36, AD-8, AD-10, AD-15, AD-22: steg 4.

Story 5.3: `/resultat/brev/` viser brevet til den som er logget inn, med
fremdriftslinjen på steg 4, KI-varselet over brevet, ✓-merket med tekstene
fra UX-DR20 og brevkortet med «Laget av KI». Uten `Brev` sendes brukeren til
det siste steget som kan nås. Testene lager `Brev`-radene selv og bruker
ingen KI (AD-17).

Story 5.5: brevet står i et tekstfelt (`name="brevtekst"`) med `lang` fra
`Analyse.sprak`, 16 linjer, `maxlength` og etiketten «Søknadsbrevet» eller
«Brevforslagene». Fullt utkast har tomme linjer mellom avsnittene, og kun
forslag har «– » foran hvert punkt. Over feltet står at endringene ikke
lagres.

Story 7.1: tekstfeltet har `data-kopier` med tekstene fra `kjerne/meldinger.py`,
statusområdet med `aria-live` finnes fra start, og steg 4 laster `kopier.js`.

Story 7.2: tekstfeltet, statusområdet og kortet «Last ned» ligger i ett
`POST`-skjema til `eksport:brev` med `csrf`, og knappen «Last ned Markdown»
sender `format=markdown`. Selve eksporten testes i `eksport/tests/`.

Story 7.3: «Last ned PDF» står foran «Last ned Markdown» i det samme kortet
og sender `format=pdf`.

Story 5.7: «Start ny søknad» står nederst, etter kortet «Last ned», som en
lenke til `/ny-soknad/` utenfor alle skjemaer. Selve bekreftelsen og
slettingen testes i `test_ny_soknad.py`.
"""

import html as htmlmodul
import re
from pathlib import Path

import pytest
from django.test import override_settings
from django.urls import reverse

from analyse.models import Analyse, Brev
from dokumenter.models import CV
from ki import modeller as ki_modeller
from kjerne import meldinger
from kjerne.grenser import BREV_MAKS
from kjerne.valg import Sprak, Svarform
from kontoer.models import Bruker

pytestmark = pytest.mark.django_db

URL = "/resultat/brev/"


def tekst(html: str) -> str:
    """Synlig tekst, med mellomrom slått sammen."""
    return " ".join(re.sub(r"<[^>]+>", " ", html).split())


def main(html: str) -> str:
    return re.search(r"<main.*?</main>", html, flags=re.S).group(0)


def tekstfeltet(html: str) -> re.Match:
    """Tekstfeltet med brevet: gruppe 1 er attributtene, gruppe 2 innholdet."""
    return re.search(r"<textarea([^>]*)>(.*?)</textarea>", html, flags=re.S)


def innhold(html: str) -> str:
    """Teksten i tekstfeltet slik nettleseren viser den (story 5.5).

    Nettleseren tar bort ett linjeskift rett etter <textarea>, og &-tegnene
    gjøres om til tegn.
    """
    rå = tekstfeltet(html).group(2)
    return htmlmodul.unescape(rå[1:] if rå.startswith("\n") else rå)


def lag_bruker(epost: str = "emma@eksempel.no") -> Bruker:
    return Bruker.objects.create_user(epost, password="hemmelig1")


def lag_analyse(bruker: Bruker, sprak: str = Sprak.NORSK) -> Analyse:
    cv = CV.objects.create(bruker=bruker, filnavn="cv.txt", fil=b"CV", tekst="CV")
    return Analyse.objects.create(cv=cv, sprak=sprak)


def lag_brev(bruker: Bruker, sprak: str = Sprak.NORSK, **felt) -> Brev:
    return Brev.objects.create(analyse=lag_analyse(bruker, sprak), **felt)


@pytest.fixture
def emma():
    return lag_bruker()


@pytest.fixture
def utkast(emma):
    return lag_brev(
        emma,
        svarform=Svarform.FULLT_UTKAST,
        avsnitt=["Jeg søker stillingen som junior utvikler.", "Jeg har brukt Python og Git."],
    )


@pytest.fixture
def forslag(emma):
    return lag_brev(
        emma,
        sprak=Sprak.ENGELSK,
        svarform=Svarform.KUN_FORSLAG,
        punkter=["Mention your Python projects.", "Say you are eager to learn SQL."],
    )


def hent(client, bruker):
    client.force_login(bruker)
    return client.get(URL)


def test_adressen_heter_analyse_brev():
    assert reverse("analyse:brev") == URL


def test_fullt_utkast_vises_som_avsnitt_i_tekstfeltet(client, emma, utkast):
    respons = hent(client, emma)
    assert respons.status_code == 200
    html = main(respons.content.decode())
    side = tekst(html)
    assert "Utkastet er klart" in side
    assert "Les gjennom og tilpass det før du sender. Lykke til!" in side
    assert "Forslagene er klare" not in side
    assert innhold(html) == "Jeg søker stillingen som junior utvikler.\n\nJeg har brukt Python og Git."
    assert 'lang="nb"' in tekstfeltet(html).group(1)


def test_kun_forslag_vises_som_punkter_i_tekstfeltet(client, emma, forslag):
    respons = hent(client, emma)
    assert respons.status_code == 200
    html = main(respons.content.decode())
    side = tekst(html)
    assert "Forslagene er klare" in side
    assert "Bruk dem når du skriver brevet ditt. Lykke til!" in side
    assert "Utkastet er klart" not in side
    assert innhold(html) == "– Mention your Python projects.\n– Say you are eager to learn SQL."
    assert 'lang="en"' in tekstfeltet(html).group(1)


@pytest.mark.parametrize(
    ("svarform", "etikett", "ikke"),
    [(Svarform.FULLT_UTKAST, "Søknadsbrevet", "Brevforslagene"), (Svarform.KUN_FORSLAG, "Brevforslagene", "Søknadsbrevet")],
)
def test_tekstfeltet_har_synlig_etikett_etter_svarform(client, emma, svarform, etikett, ikke):
    lag_brev(emma, svarform=svarform, avsnitt=["Avsnitt."], punkter=["Punkt."])
    html = main(hent(client, emma).content.decode())
    assert f'<label for="brevtekst">{etikett}</label>' in html
    assert ikke not in html


def test_tekstfeltet_har_fast_name_16_linjer_og_maxlength(client, emma, utkast):
    attributter = tekstfeltet(main(hent(client, emma).content.decode())).group(1)
    assert 'id="brevtekst"' in attributter
    assert 'name="brevtekst"' in attributter
    assert 'rows="16"' in attributter
    assert f'maxlength="{BREV_MAKS}"' in attributter
    assert 'class="felt brev"' in attributter


def test_teksten_om_at_endringer_ikke_lagres_star_over_feltet(client, emma, utkast):
    html = main(hent(client, emma).content.decode())
    melding = "Endringene dine lagres ikke. Kopier eller last ned når du er ferdig."
    assert melding in html
    assert html.index(melding) < html.index("<textarea")
    assert 'aria-describedby="brevtekst-hjelp"' in tekstfeltet(html).group(1)


def test_tekstfeltet_sendes_bare_med_eksportskjemaet(client, emma, utkast):
    # Den redigerte teksten lagres aldri (AD-10, AD-22). Fra story 7.2 ligger feltet i
    # skjemaet til eksporten. Andre skjemaer på siden (5.6 og 5.7) skal ikke ta det med.
    html = main(hent(client, emma).content.decode())
    skjemaer = re.findall(r"<form.*?</form>", html, flags=re.S)
    med_tekstfelt = [skjema for skjema in skjemaer if "<textarea" in skjema]
    assert len(med_tekstfelt) == 1
    assert f'action="{reverse("eksport:brev")}"' in med_tekstfelt[0]
    assert not re.search(r"\sform=", tekstfeltet(html).group(1))


def test_tekstfeltet_fylles_ikke_inn_igjen_av_nettleseren(client, emma, utkast):
    # Firefox fyller ellers inn den redigerte teksten igjen når siden lastes på nytt.
    attributter = tekstfeltet(main(hent(client, emma).content.decode())).group(1)
    assert 'autocomplete="off"' in attributter


def test_visningen_leser_svarform_og_ikke_hvilket_felt_som_har_innhold(client, emma):
    # Visningen følger Brev.svarform (AD-8), også om det andre feltet har tekst.
    lag_brev(emma, svarform=Svarform.KUN_FORSLAG, avsnitt=["Avsnitt."], punkter=["Punkt."])
    assert innhold(main(hent(client, emma).content.decode())) == "– Punkt."


def test_tomme_avsnitt_vises_ikke(client, emma):
    lag_brev(emma, avsnitt=["Første.", "   ", "", "Andre."])
    assert innhold(main(hent(client, emma).content.decode())) == "Første.\n\nAndre."


def test_malen_har_linjeskift_rett_etter_textarea(client, emma):
    # Nettleseren tar bort ett linjeskift rett etter <textarea>. Malen har derfor et ekstra,
    # så et linjeskift først i teksten ikke forsvinner.
    lag_brev(emma, avsnitt=["Hei."])
    rå = tekstfeltet(main(hent(client, emma).content.decode())).group(2)
    assert rå == "\nHei."


def test_fremdriftslinjen_star_pa_steg_4(client, emma, utkast):
    html = hent(client, emma).content.decode()
    aktivt = re.search(r'<li class="fremdrift-steg fremdrift-steg--aktivt" aria-current="step">.*?</li>', html, flags=re.S)
    assert "Søknad" in tekst(aktivt.group(0))
    assert html.count("fremdrift-steg--fullfort") == 3
    assert 'data-steg="4"' in html
    assert "<title>Søknad – Søknadshjelpen</title>" in html


def test_ki_varselet_over_brevet_og_ki_merket_fra_maldelene(client, emma, utkast):
    respons = hent(client, emma)
    maler = [mal.name for mal in respons.templates]
    assert "felles/ki_varsel.html" in maler
    assert "felles/ki_merke.html" in maler

    html = main(respons.content.decode())
    assert html.count("KI kan gjøre feil – les gjennom før du sender.") == 1
    assert html.index('class="ki-varsel"') < html.index('class="kort"')
    kort = re.search(r'<section class="kort".*?</section>', html, flags=re.S).group(0)
    assert "Laget av KI" in kort


def test_en_h1_per_side(client, emma, utkast):
    html = main(hent(client, emma).content.decode())
    assert html.count("<h1") == 1


def test_html_i_teksten_vises_escapet(client, emma):
    lag_brev(emma, avsnitt=["<script>x</script>", "<b>fet</b>"])
    html = hent(client, emma).content.decode()
    assert "<script>x</script>" not in html
    assert "&lt;script&gt;x&lt;/script&gt;" in html
    assert "&lt;b&gt;fet&lt;/b&gt;" in html


def test_html_i_punktene_vises_escapet(client, emma):
    lag_brev(emma, svarform=Svarform.KUN_FORSLAG, punkter=["<img src=x onerror=alert(1)>"])
    html = hent(client, emma).content.decode()
    assert "<img src=x" not in html
    assert "&lt;img src=x onerror=alert(1)&gt;" in html


def test_tekst_som_lukker_tekstfeltet_vises_escapet(client, emma):
    lag_brev(emma, avsnitt=["</textarea><script>x</script>"])
    html = hent(client, emma).content.decode()
    assert "</textarea><script>" not in html
    assert innhold(main(html)) == "</textarea><script>x</script>"


def test_to_brukere_ser_bare_sitt_eget_brev(client, emma):
    jonas = lag_bruker("jonas@eksempel.no")
    lag_brev(emma, avsnitt=["Emmas brev."])
    lag_brev(jonas, avsnitt=["Jonas sitt brev."])

    html = hent(client, emma).content.decode()
    assert "Emmas brev." in html
    assert "Jonas sitt brev." not in html

    client.logout()
    html = hent(client, jonas).content.decode()
    assert "Jonas sitt brev." in html
    assert "Emmas brev." not in html


@pytest.mark.parametrize(
    ("lag", "sti"),
    [
        (lambda bruker: None, "/cv/"),
        (lambda bruker: CV.objects.create(bruker=bruker, filnavn="cv.txt", fil=b"CV", tekst="CV"), "/analyse/"),
        (lag_analyse, "/resultat/"),
    ],
)
def test_uten_brev_sendes_brukeren_til_siste_steg(client, emma, lag, sti):
    lag(emma)
    respons = hent(client, emma)
    assert respons.status_code == 302
    assert respons["Location"] == sti


def test_annen_brukers_brev_teller_ikke(client, emma):
    lag_brev(lag_bruker("jonas@eksempel.no"), avsnitt=["Jonas sitt brev."])
    respons = hent(client, emma)
    assert respons.status_code == 302
    assert respons["Location"] == "/cv/"


def test_ikke_innlogget_sendes_til_logg_inn(client, utkast):
    respons = client.get(URL)
    assert respons.status_code == 302
    assert respons["Location"] == f"{reverse('kontoer:logg_inn')}?next={URL}"


@override_settings(TESTMODUS=False)
def test_redigert_tekst_som_sendes_med_nytt_brev_lagres_ikke(client, emma, utkast, falsk_ki):
    # Den redigerte teksten lagres aldri (AD-10, AD-22). Kommer den med i en
    # POST fra «Lag nytt brev» (story 5.6), lagres bare KI-svaret.
    falsk_ki(svar={"brev": ki_modeller.Brev(svarform="fullt_utkast", avsnitt=["Nytt avsnitt."], punkter=[])})
    client.force_login(emma)
    respons = client.post(
        URL,
        {"tone": "formell", "svarform": "fullt_utkast", "fra": "steg4", "brevtekst": "Endret tekst."},
    )
    assert respons.status_code == 302
    assert respons["Location"] == URL
    brev = Brev.objects.get()
    assert brev.avsnitt == ["Nytt avsnitt."]
    assert "Endret tekst." not in " ".join(brev.avsnitt + brev.punkter)
    assert "Endret tekst." not in str(dict(client.session))


def test_head_godtas(client, emma, utkast):
    client.force_login(emma)
    assert client.head(URL).status_code == 200


def test_siden_lagres_ikke_i_hurtigbufferen(client, emma, utkast):
    respons = hent(client, emma)
    assert "no-store" in respons["Cache-Control"]


def test_merket_skaleres_inn_bare_ved_nytt_brev(client, emma, utkast):
    client.force_login(emma)
    okt = client.session
    okt["nytt_brev"] = True
    okt.save()

    html = client.get(URL).content.decode()
    assert 'class="utkast-merke utkast-merke--nytt"' in html

    # Flagget brukes bare én gang.
    assert "nytt_brev" not in client.session
    html = client.get(URL).content.decode()
    assert 'class="utkast-merke"' in html
    assert "utkast-merke--nytt" not in html


def test_flagget_brukes_ikke_opp_ved_viderekobling_uten_brev(client, emma):
    client.force_login(emma)
    okt = client.session
    okt["nytt_brev"] = True
    okt.save()

    assert client.get(URL).status_code == 302
    assert client.session["nytt_brev"] is True


def test_merket_star_stille_uten_nytt_brev(client, emma, utkast):
    html = hent(client, emma).content.decode()
    assert 'class="utkast-merke"' in html
    assert "utkast-merke--nytt" not in html


def test_brev_i_databasen_er_uendret_etter_at_siden_er_vist(client, emma, utkast):
    for _ in range(2):
        hent(client, emma)
    utkast.refresh_from_db()
    assert utkast.avsnitt == [
        "Jeg søker stillingen som junior utvikler.",
        "Jeg har brukt Python og Git.",
    ]


def test_brevteksten_legges_ikke_i_okten(client, emma, utkast):
    hent(client, emma)
    okt = client.session
    verdier = " ".join(str(okt[nokkel]) for nokkel in okt.keys())
    for avsnitt in utkast.avsnitt:
        assert avsnitt not in verdier


def test_malen_bruker_ikke_safe():
    mal = Path(__file__).resolve().parents[2] / "templates" / "analyse" / "brev.html"
    # Kommentaren øverst i malen nevner regelen, så den tas bort først.
    innhold = re.sub(
        r"{% comment %}.*?{% endcomment %}", "", mal.read_text(encoding="utf-8"), flags=re.S
    )
    assert not re.search(r"\|\s*safe\b", innhold)
    assert not re.search(r"filter\s+safe\b", innhold)
    assert "autoescape off" not in innhold


# Story 7.1: kopier teksten (FR-22, UX-DR22, AD-15, AD-17). Selve kopieringen er
# JavaScript og testes for hånd etter docs/testplan.md.


def test_tekstfeltet_har_data_attributtene_til_kopier_js(client, emma, utkast):
    attributter = tekstfeltet(main(hent(client, emma).content.decode())).group(1)
    assert 'data-kopier="kopier-status"' in attributter
    for navn, melding in (
        ("knapp", meldinger.KOPIER_KNAPP),
        ("ok", meldinger.KOPIERT),
        ("markert", meldinger.KOPIER_MARKERT),
    ):
        assert f'data-kopier-{navn}="{htmlmodul.escape(melding)}"' in attributter


def test_statusomradet_finnes_fra_start_og_er_tomt(client, emma, utkast):
    html = main(hent(client, emma).content.decode())
    assert '<p class="kopier-status" id="kopier-status" aria-live="polite"></p>' in html
    assert html.index("</textarea>") < html.index('id="kopier-status"')


def test_steg_4_laster_kopier_js_med_defer(client, emma, utkast):
    html = hent(client, emma).content.decode()
    assert re.search(r'<script src="/static/js/kopier\.js" defer></script>', html)


def test_knappen_finnes_ikke_uten_javascript(client, emma, utkast):
    # Knappen legges inn av kopier.js, så HTML-en fra serveren har den ikke (UX-DR22).
    # Andre knapper (5.6, 5.7 og 7.2) kan komme på siden. Bare kopieringsknappen sjekkes.
    html = main(hent(client, emma).content.decode())
    assert meldinger.KOPIER_KNAPP not in tekst(html.replace(tekstfeltet(html).group(0), ""))
    assert "kopier-rad" not in html


def test_andre_sider_laster_ikke_kopier_js(client, emma):
    client.force_login(emma)
    html = client.get(reverse("kontoer:min_konto")).content.decode()
    assert "kopier.js" not in html


def kopier_js_uten_kommentarer() -> str:
    skript = (Path(__file__).resolve().parents[2] / "static" / "js" / "kopier.js").read_text(
        encoding="utf-8"
    )
    return re.sub(r"/\*.*?\*/|//[^\n]*", "", skript, flags=re.S)


def funksjon(kode: str, navn: str) -> str:
    """Kroppen til en funksjon i kopier.js. Slutten finnes ut fra innrykket: den første
    linjen som bare er fire mellomrom og }."""
    treff = re.search(rf"function {navn}\(.*?\n    \}}\n", kode, flags=re.S)
    assert treff, f"fant ikke function {navn} i kopier.js"
    return treff.group(0)


def test_kopier_js_har_ingen_egen_tekst_og_ingen_cdn():
    kode = kopier_js_uten_kommentarer()
    for melding in (meldinger.KOPIER_KNAPP, meldinger.KOPIERT, "Ctrl+C"):
        assert melding not in kode
    assert "http" not in kode


# Issue #142: VoiceOver leste ikke «Kopiert!» ved andre trykk, og leste brevet i stedet
# for meldingen om Ctrl+C. Rettingen er JavaScript, så testene leser skriptet som tekst
# og vakter mot at den fjernes. Skjermleseren prøves for hånd etter docs/testplan.md.


def test_kopier_js_gjor_teksten_ulik_ved_hvert_trykk():
    # Et hardt mellomrom på slutten annenhver gang, så teksten aldri er lik den forrige.
    kode = kopier_js_uten_kommentarer()
    skriv = funksjon(kode, "skriv")
    assert "hardtMellomrom = !hardtMellomrom;" in skriv
    assert 'hardtMellomrom ? tekst + "\\u00a0" : tekst' in skriv
    assert "status.textContent = ny;" in skriv
    # Flagget må leve mellom trykkene, så det står utenfor skriv.
    assert "var hardtMellomrom = false;" in kode
    assert "var hardtMellomrom = false;" not in skriv


def test_kopier_js_setter_aria_live_for_hver_melding():
    kode = kopier_js_uten_kommentarer()
    skriv = funksjon(kode, "skriv")
    # aria-live settes før teksten endres.
    assert skriv.index('status.setAttribute("aria-live", aria);') < skriv.index(
        'status.textContent = "";'
    )
    assert 'skriv(okTekst, "polite");' in funksjon(kode, "kopiert")
    marker = funksjon(kode, "markerTeksten")
    # Meldingen om Ctrl+C skrives med assertive, et sekund etter at fokus er flyttet
    # til feltet. Med 50 ms leste VoiceOver bare brevet (prøvd 2026-12-09).
    kall = 'skriv(markertTekst, "assertive", VENT_ETTER_FOKUS_MS);'
    assert kall in marker
    assert marker.index("felt.focus();") < marker.index(kall)
    assert "var VENT_ETTER_FOKUS_MS = 1000;" in kode
    assert "}, venteMs || 50);" in skriv


# Story 7.2: laste ned som Markdown (FR-23, UX-DR29, AD-10, AD-20). Selve eksporten
# testes i eksport/tests/test_markdown_view.py.


def eksportskjemaet(html: str) -> str:
    """Skjemaet med action til eksport:brev, uansett rekkefølgen på attributtene."""
    action = re.escape(f'action="{reverse("eksport:brev")}"')
    skjema = re.search(rf"<form\b[^>]*{action}[^>]*>.*?</form>", html, flags=re.S).group(0)
    assert re.match(r'<form\b[^>]*method="post"', skjema)
    return skjema


def test_eksportskjemaet_omslutter_feltet_statusen_og_kortet_last_ned(client, emma, utkast):
    skjema = eksportskjemaet(main(hent(client, emma).content.decode()))
    assert 'name="csrfmiddlewaretoken"' in skjema
    assert skjema.index("<textarea") < skjema.index('id="kopier-status"') < skjema.index("Last ned</h3>")
    kort = re.search(r'<section class="kort last-ned".*?</section>', skjema, flags=re.S).group(0)
    assert '<h3 id="last-ned-tittel">Last ned</h3>' in kort
    assert re.search(
        r'<button type="submit" class="knapp knapp--sekundaer" name="format" value="markdown">Last ned Markdown</button>',
        kort,
    )


def test_last_ned_kommer_etter_kopieringen(client, emma, utkast):
    # kopier.js legger knappen rett etter tekstfeltet, så kortet står under kopieringen.
    html = main(hent(client, emma).content.decode())
    assert html.index("</textarea>") < html.index('id="kopier-status"') < html.index("Last ned Markdown")


def test_kopieringsknappen_sender_ikke_skjemaet():
    # Knappen ligger i eksportskjemaet fra 7.2, så den må ha type="button".
    skript = (Path(__file__).resolve().parents[2] / "static" / "js" / "kopier.js").read_text(
        encoding="utf-8"
    )
    assert 'knapp.type = "button";' in skript


def test_tekstfeltet_har_ikke_feil_uten_eksport(client, emma, utkast):
    respons = hent(client, emma)
    html = respons.content.decode()
    assert "aria-invalid" not in tekstfeltet(html).group(1)
    assert "Noe må rettes" not in html
    assert "<title>Søknad – Søknadshjelpen</title>" in html


# Story 7.3: laste ned som PDF (FR-23). Selve eksporten testes i
# eksport/tests/test_pdf_view.py.


def test_last_ned_pdf_star_foran_markdown_i_samme_skjema(client, emma, utkast):
    skjema = eksportskjemaet(main(hent(client, emma).content.decode()))
    kort = re.search(r'<section class="kort last-ned".*?</section>', skjema, flags=re.S).group(0)
    knapper = re.findall(r"<button\b[^>]*>[^<]*</button>", kort)
    assert knapper == [
        '<button type="submit" class="knapp knapp--sekundaer" name="format" value="pdf">Last ned PDF</button>',
        '<button type="submit" class="knapp knapp--sekundaer" name="format" value="markdown">Last ned Markdown</button>',
    ]


# Story 5.7: Start ny søknad (FR-16, UX-DR25). Bekreftelsen og slettingen
# testes i test_ny_soknad.py.

def start_ny_lenke() -> str:
    return f'<a class="knapp knapp--sekundaer" href="{reverse("analyse:ny_soknad")}">Start ny søknad</a>'


def test_start_ny_soknad_star_nederst_etter_last_ned(client, emma, utkast):
    html = main(hent(client, emma).content.decode())
    lenke = start_ny_lenke()
    assert reverse("analyse:ny_soknad") == "/ny-soknad/"
    assert html.count(lenke) == 1
    skjema = eksportskjemaet(html)
    assert "Last ned</h3>" in skjema
    assert html.index(skjema) + len(skjema) <= html.index(lenke)


def test_start_ny_soknad_ligger_ikke_i_noe_skjema(client, emma, utkast):
    html = main(hent(client, emma).content.decode())
    for skjema in re.findall(r"<form\b.*?</form>", html, flags=re.S):
        assert "Start ny søknad" not in skjema
        assert "/ny-soknad/" not in skjema

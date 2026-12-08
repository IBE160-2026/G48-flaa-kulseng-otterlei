"""FR-6, FR-7, FR-14, NFR-4, UX-DR7, UX-DR15, UX-DR20, UX-DR36, AD-8, AD-10, AD-15, AD-22: steg 4.

Story 5.3: `/resultat/brev/` viser brevet til den som er logget inn, med
fremdriftslinjen på steg 4, KI-varselet over brevet, ✓-merket med tekstene
fra UX-DR20 og brevkortet med «Laget av KI». Fullt utkast vises som avsnitt
og kun forslag som punktliste, med `lang` fra `Analyse.sprak`. Uten `Brev`
sendes brukeren til det siste steget som kan nås. Testene lager `Brev`-radene
selv og bruker ingen KI (AD-17).
"""

import re
from pathlib import Path

import pytest
from django.urls import reverse

from analyse.models import Analyse, Brev
from dokumenter.models import CV
from kjerne.valg import Sprak, Svarform
from kontoer.models import Bruker

pytestmark = pytest.mark.django_db

URL = "/resultat/brev/"


def tekst(html: str) -> str:
    """Synlig tekst, med mellomrom slått sammen."""
    return " ".join(re.sub(r"<[^>]+>", " ", html).split())


def main(html: str) -> str:
    return re.search(r"<main.*?</main>", html, flags=re.S).group(0)


def brevet(html: str) -> str:
    """Innholdet i <div class="brev">."""
    return re.search(r'<div class="brev".*?</div>', html, flags=re.S).group(0)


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


def test_fullt_utkast_vises_som_avsnitt(client, emma, utkast):
    respons = hent(client, emma)
    assert respons.status_code == 200
    html = main(respons.content.decode())
    side = tekst(html)
    assert "Utkastet er klart" in side
    assert "Les gjennom og tilpass det før du sender. Lykke til!" in side
    assert "Forslagene er klare" not in side
    assert "Søknadsbrevet" in side

    blokk = brevet(html)
    assert 'lang="nb"' in blokk
    assert re.findall(r"<p>(.*?)</p>", blokk) == [
        "Jeg søker stillingen som junior utvikler.",
        "Jeg har brukt Python og Git.",
    ]
    assert "<ul>" not in blokk


def test_kun_forslag_vises_som_punktliste(client, emma, forslag):
    respons = hent(client, emma)
    assert respons.status_code == 200
    html = main(respons.content.decode())
    side = tekst(html)
    assert "Forslagene er klare" in side
    assert "Bruk dem når du skriver brevet ditt. Lykke til!" in side
    assert "Utkastet er klart" not in side
    assert "Brevforslagene" in side

    blokk = brevet(html)
    assert 'lang="en"' in blokk
    assert blokk.count("<ul>") == 1
    assert re.findall(r"<li>(.*?)</li>", blokk) == [
        "Mention your Python projects.",
        "Say you are eager to learn SQL.",
    ]
    assert "<p>" not in blokk


def test_visningen_leser_svarform_og_ikke_hvilket_felt_som_har_innhold(client, emma):
    # Visningen følger Brev.svarform (AD-8), også om det andre feltet har tekst.
    lag_brev(emma, svarform=Svarform.KUN_FORSLAG, avsnitt=["Avsnitt."], punkter=["Punkt."])
    blokk = brevet(main(hent(client, emma).content.decode()))
    assert "<li>Punkt.</li>" in blokk
    assert "Avsnitt." not in blokk


def test_tomme_avsnitt_vises_ikke(client, emma):
    lag_brev(emma, avsnitt=["Første.", "   ", "", "Andre."])
    blokk = brevet(main(hent(client, emma).content.decode()))
    assert re.findall(r"<p>(.*?)</p>", blokk) == ["Første.", "Andre."]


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
    # Stegene er ikke bygget ennå (Epic 2 og 3), så adressen gir 404 til da.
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


def test_post_gir_405(client, emma, utkast):
    client.force_login(emma)
    assert client.post(URL).status_code == 405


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

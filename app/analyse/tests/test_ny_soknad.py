"""FR-16, UX-DR25, UX-DR28, AD-8, AD-10, AD-22: Start ny søknad (story 5.7).

Matrisen i spec-en for story 5.7: bekreftelsen med `GET`, slettingen med
`POST`, andre brukeres rader, uten analyse (`GET` og `POST`), ikke innlogget
og `PUT`/`DELETE`. I tillegg `slett_analyse` alene (også at den ikke leser
feltene i analysen og virker når brevet ikke kan dekrypteres, issue #136), at siden bruker
`felles/bekreftelse.html` med hovedknapp og ikke fareknapp, at «Avbryt» går
til steg 4 uten å slette noe, og at `no-store` står i `Cache-Control`.
Testene lager radene selv og bruker ingen KI (AD-17).
"""

import re

import pytest
from django.contrib.messages import get_messages
from django.db import connection
from django.test import Client
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from analyse import tjenester
from analyse.models import Analyse, Brev, CVForbedring
from dokumenter.models import CV
from kjerne.fremdrift import STEG
from kontoer.models import Bruker

pytestmark = pytest.mark.django_db

URL = "/ny-soknad/"
TEKST = "Analysen og utkastet slettes. CV-en beholdes."


def tekst(html: str) -> str:
    return " ".join(re.sub(r"<[^>]+>", " ", html).split())


def main(html: str) -> str:
    return re.search(r"<main.*?</main>", html, flags=re.S).group(0)


def lag_bruker(epost: str = "emma@eksempel.no") -> Bruker:
    return Bruker.objects.create_user(epost, password="hemmelig1")


def lag_cv(bruker: Bruker) -> CV:
    return CV.objects.create(bruker=bruker, filnavn="cv.txt", fil=b"CV", tekst="CV")


def lag_alt(bruker: Bruker) -> CV:
    """`CV` → `Analyse` → `Brev` og `CVForbedring` for brukeren."""
    cv = lag_cv(bruker)
    analyse = Analyse.objects.create(cv=cv)
    Brev.objects.create(analyse=analyse, avsnitt=["Jeg søker stillingen."])
    CVForbedring.objects.create(analyse=analyse)
    return cv


@pytest.fixture
def emma():
    return lag_bruker()


@pytest.fixture
def jonas():
    return lag_bruker("jonas@eksempel.no")


def alt_finnes(bruker: Bruker) -> bool:
    return (
        CV.objects.filter(bruker=bruker).exists()
        and Analyse.objects.filter(cv__bruker=bruker).exists()
        and Brev.objects.filter(analyse__cv__bruker=bruker).exists()
        and CVForbedring.objects.filter(analyse__cv__bruker=bruker).exists()
    )


# Adressen og tjenesten


def test_adressen_heter_analyse_ny_soknad():
    assert reverse("analyse:ny_soknad") == URL


def test_slett_analyse_sletter_analysen_brevet_og_cv_forslagene_men_ikke_cv_en(emma, jonas):
    cv = lag_alt(emma)
    lag_alt(jonas)

    tjenester.slett_analyse(emma)

    assert CV.objects.filter(pk=cv.pk).exists()
    assert not Analyse.objects.filter(cv__bruker=emma).exists()
    assert not Brev.objects.filter(analyse__cv__bruker=emma).exists()
    assert not CVForbedring.objects.filter(analyse__cv__bruker=emma).exists()
    assert alt_finnes(jonas)


@pytest.mark.parametrize("med_cv", [True, False])
def test_slett_analyse_uten_analyse_gir_ingen_feil(emma, med_cv):
    if med_cv:
        lag_cv(emma)
    tjenester.slett_analyse(emma)
    assert CV.objects.filter(bruker=emma).exists() is med_cv


def test_slett_analyse_leser_ikke_feltene_i_analysen(emma):
    """Issue #136: `.only("pk")`, så krypterte felt fra 3.3 ikke dekrypteres (AD-9)."""
    lag_alt(emma)
    with CaptureQueriesContext(connection) as sporringer:
        tjenester.slett_analyse(emma)
    utvalg = [
        s["sql"]
        for s in sporringer.captured_queries
        if s["sql"].startswith("SELECT") and 'FROM "analyse_analyse"' in s["sql"]
    ]
    assert utvalg
    assert all('"analyse_analyse"."sprak"' not in sql for sql in utvalg)


def test_slett_analyse_virker_nar_brevet_ikke_kan_dekrypteres(emma):
    """Issue #136: slettingen virker også etter at nøkkelen er byttet (AD-9)."""
    lag_alt(emma)
    with connection.cursor() as cursor:
        cursor.execute("UPDATE analyse_brev SET avsnitt = %s, punkter = %s", ["uleselig", "uleselig"])

    tjenester.slett_analyse(emma)

    assert not Analyse.objects.filter(cv__bruker=emma).exists()
    assert not Brev.objects.exists()


# Bekreftelsen


def test_get_viser_bekreftelsen_og_sletter_ingenting(client, emma):
    lag_alt(emma)
    client.force_login(emma)
    respons = client.get(URL)
    assert respons.status_code == 200
    assert "analyse/ny_soknad.html" in [mal.name for mal in respons.templates]
    assert "felles/bekreftelse.html" in [mal.name for mal in respons.templates]

    html = respons.content.decode()
    assert "<title>Start ny søknad – Søknadshjelpen</title>" in html
    assert html.count("<h1") == 1
    assert "<h1>Start ny søknad</h1>" in html
    assert TEKST in tekst(main(html))
    assert '<form method="post" class="bekreftelse" data-en-gang>' in html
    assert 'class="knapp knapp--hoved">Start ny søknad</button>' in html
    assert "knapp--fare" not in main(html)
    avbryt = reverse("analyse:brev")
    assert f'<a class="knapp knapp--sekundaer" href="{avbryt}">Avbryt</a>' in html

    assert alt_finnes(emma)


def test_avbryt_gar_til_det_siste_steget_med_analyse_uten_brev(client, emma):
    Analyse.objects.create(cv=lag_cv(emma))
    client.force_login(emma)
    html = client.get(URL).content.decode()
    avbryt = STEG[2].sti
    assert f'<a class="knapp knapp--sekundaer" href="{avbryt}">Avbryt</a>' in html


def test_head_sletter_ingenting(client, emma):
    lag_alt(emma)
    client.force_login(emma)
    assert client.head(URL).status_code == 200
    assert alt_finnes(emma)


def test_siden_sendes_ikke_med_cache(client, emma):
    lag_alt(emma)
    client.force_login(emma)
    assert "no-store" in client.get(URL)["Cache-Control"]


def test_avbryt_gar_til_steg_4_og_sletter_ingenting(client, emma):
    lag_alt(emma)
    client.force_login(emma)
    html = client.get(URL).content.decode()
    avbryt = re.search(r'<a class="knapp knapp--sekundaer" href="([^"]+)">Avbryt</a>', html).group(1)
    respons = client.get(avbryt)
    assert respons.status_code == 200
    assert "analyse/brev.html" in [mal.name for mal in respons.templates]
    assert alt_finnes(emma)


# Slettingen


def test_post_med_csrf_sletter_analysen_og_sender_til_cv(emma):
    cv = lag_alt(emma)
    client = Client(enforce_csrf_checks=True)
    client.force_login(emma)
    side = client.get(URL).content.decode()
    token = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', side).group(1)

    respons = client.post(URL, {"csrfmiddlewaretoken": token})
    assert respons.status_code == 302
    assert respons["Location"] == STEG[0].sti == "/cv/"
    assert CV.objects.filter(pk=cv.pk).exists()
    assert not Analyse.objects.exists()
    assert not Brev.objects.exists()
    assert not CVForbedring.objects.exists()


def test_post_uten_csrf_avvises(emma):
    lag_alt(emma)
    client = Client(enforce_csrf_checks=True)
    client.force_login(emma)
    assert client.post(URL).status_code == 403
    assert alt_finnes(emma)


def test_post_sletter_ikke_andre_brukeres_rader(client, emma, jonas):
    lag_alt(emma)
    lag_alt(jonas)
    client.force_login(emma)
    client.post(URL)
    assert not Analyse.objects.filter(cv__bruker=emma).exists()
    assert alt_finnes(jonas)


def test_post_gir_ingen_melding(client, emma):
    lag_alt(emma)
    client.force_login(emma)
    respons = client.post(URL)
    assert list(get_messages(respons.wsgi_request)) == []


def test_dobbelt_trykk_gir_ingen_feil(client, emma):
    lag_alt(emma)
    client.force_login(emma)
    for _ in range(2):
        respons = client.post(URL)
        assert respons.status_code == 302
        assert respons["Location"] == "/cv/"
        assert not Analyse.objects.filter(cv__bruker=emma).exists()
    assert CV.objects.filter(bruker=emma).exists()


# Uten analyse


@pytest.mark.parametrize(
    ("med_cv", "sti"),
    [(True, "/analyse/"), (False, "/cv/")],
)
def test_get_uten_analyse_sendes_til_siste_steg(client, emma, med_cv, sti):
    if med_cv:
        lag_cv(emma)
    client.force_login(emma)
    respons = client.get(URL)
    assert respons.status_code == 302
    assert respons["Location"] == sti == tjenester.sti_til_siste_steg(emma)


@pytest.mark.parametrize("med_cv", [True, False])
def test_post_uten_analyse_sender_til_cv_uten_feil(client, emma, med_cv):
    if med_cv:
        lag_cv(emma)
    client.force_login(emma)
    respons = client.post(URL)
    assert respons.status_code == 302
    assert respons["Location"] == "/cv/"
    assert CV.objects.filter(bruker=emma).exists() is med_cv


# Innlogging og metoder


@pytest.mark.parametrize("metode", ["get", "post"])
def test_ikke_innlogget_sendes_til_logg_inn_og_ingenting_slettes(client, emma, metode):
    lag_alt(emma)
    respons = getattr(client, metode)(URL)
    assert respons.status_code == 302
    assert respons["Location"] == f"{reverse('kontoer:logg_inn')}?next={URL}"
    assert alt_finnes(emma)


@pytest.mark.parametrize("metode", ["put", "delete"])
@pytest.mark.parametrize("innlogget", [True, False])
def test_andre_metoder_gir_405(client, emma, metode, innlogget):
    lag_alt(emma)
    if innlogget:
        client.force_login(emma)
    assert getattr(client, metode)(URL).status_code == 405
    assert alt_finnes(emma)

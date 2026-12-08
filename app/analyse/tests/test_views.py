"""FR-13, FR-14, AD-10, AD-22, UX-DR35: `/` sender brukeren til steget sitt.

Besøkende går til Logg inn med `next=/`. Innloggede går til steg 1 (`/cv/`)
når `siste_steg` er 1 eller 2, og ellers til stien for steget i
`kjerne.fremdrift.STEG`. Etter innlogging og registrering havner brukeren
derfor i steg 1. `/` har `never_cache` og godtar bare `GET` og `HEAD`.
Testene logger inn med `force_login`.
"""

import pytest
from django.urls import reverse

from analyse.models import Analyse, Brev
from dokumenter.models import CV
from kontoer.models import Bruker

pytestmark = pytest.mark.django_db


@pytest.fixture
def emma():
    return Bruker.objects.create_user("emma@eksempel.no", "hemmelig1")


@pytest.fixture
def innlogget(client, emma):
    client.force_login(emma)
    return client


def test_adressen():
    assert reverse("analyse:start") == "/"


def test_besokende_sendes_til_logg_inn(client):
    respons = client.get("/")
    assert respons.status_code == 302
    assert respons["Location"] == "/logg-inn/?next=/"


def test_uten_cv_til_steg_1(innlogget):
    respons = innlogget.get("/")
    assert respons.status_code == 302
    assert respons["Location"] == "/cv/"


def test_med_cv_til_steg_1(innlogget, emma):
    # Steg 2 finnes ikke før Epic 3. Med CV står brukeren i steg 1 med teksten.
    CV.objects.create(bruker=emma, filnavn="cv.txt", fil=b"CV", tekst="CV")
    assert innlogget.get("/")["Location"] == "/cv/"


def test_med_analyse_til_steg_3(innlogget, emma):
    cv = CV.objects.create(bruker=emma, filnavn="cv.txt", fil=b"CV", tekst="CV")
    Analyse.objects.create(cv=cv)
    assert innlogget.get("/")["Location"] == "/resultat/"


def test_med_brev_til_steg_4(innlogget, emma):
    cv = CV.objects.create(bruker=emma, filnavn="cv.txt", fil=b"CV", tekst="CV")
    Brev.objects.create(analyse=Analyse.objects.create(cv=cv))
    assert innlogget.get("/")["Location"] == "/resultat/brev/"


def test_sendes_ikke_med_cache(innlogget):
    assert "no-store" in innlogget.get("/")["Cache-Control"]


def test_godtar_bare_get_og_head(innlogget):
    assert innlogget.head("/").status_code == 302
    assert innlogget.post("/").status_code == 405


def test_post_uten_innlogging_gir_405(client):
    # Metoden sjekkes før innloggingen.
    assert client.post("/").status_code == 405


def test_innlogging_havner_i_steg_1(client, emma):
    respons = client.post(
        reverse("kontoer:logg_inn"),
        {"username": "emma@eksempel.no", "password": "hemmelig1"},
        follow=True,
    )
    assert respons.redirect_chain == [("/", 302), ("/cv/", 302)]
    assert "<h1>Hvilken CV vil du bruke?</h1>" in respons.content.decode()


def test_registrering_havner_i_steg_1(client):
    respons = client.post(
        reverse("kontoer:registrer"),
        {"email": "ny@eksempel.no", "passord": "hemmelig1", "personvern": "on"},
        follow=True,
    )
    assert respons.redirect_chain == [("/", 302), ("/cv/", 302)]
    assert "<h1>Hvilken CV vil du bruke?</h1>" in respons.content.decode()


def test_appnavnet_i_topplinjen_lenker_til_start(innlogget):
    html = innlogget.get("/cv/").content.decode()
    assert '<a class="topplinje-navn topplinje-lenke" href="/">Søknadshjelpen</a>' in html

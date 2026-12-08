"""AD-9: mellomvaren sender brukeren til siden for dekrypteringsfeil.

Testene her har ikke tilgang til databasen, så de viser også at siden vises
uten å lese databasen.
"""

import re

import pytest
from django.http import HttpResponse
from django.test import RequestFactory, override_settings
from django.urls import include, path, reverse

from kjerne import meldinger
from kjerne.feil import BrukerFeil, Dekrypteringsfeil
from kjerne.mellomvare import DekrypteringsfeilMellomvare


def view_som_ikke_kan_dekryptere(request):
    raise Dekrypteringsfeil


urlpatterns = [
    # Topplinjen lenker til `/` (analyse:start) fra story 2.2.
    path("", include("analyse.urls")),
    path("", include("kjerne.urls")),
    path("feiler/", view_som_ikke_kan_dekryptere),
]


def tekst(html: str) -> str:
    return " ".join(re.sub(r"<[^>]+>", " ", html).split())


def test_adressen_til_siden():
    assert reverse("kjerne:dokumenter_uleselige") == "/dokumenter-kan-ikke-leses/"


def test_mellomvaren_star_sist():
    from django.conf import settings

    assert settings.MIDDLEWARE[-1] == "kjerne.mellomvare.DekrypteringsfeilMellomvare"


@pytest.mark.urls(__name__)
def test_dekrypteringsfeil_sender_brukeren_til_siden(client):
    svar = client.get("/feiler/")
    assert svar.status_code == 302
    assert svar["Location"] == "/dokumenter-kan-ikke-leses/"


@pytest.mark.urls(__name__)
def test_siden_forklarer_feilen_med_banneret_i_testmodus(client):
    svar = client.get("/feiler/", follow=True)
    assert svar.status_code == 200
    html = svar.content.decode("utf-8")
    assert "<h1>Dokumentene dine kan ikke leses</h1>" in html
    assert "<title>Dokumentene dine kan ikke leses – Søknadshjelpen</title>" in html
    assert html.count("<h1>") == 1
    synlig = tekst(html)
    assert (
        "Dokumentene dine er lagret kryptert, og nøkkelen i app/.env passer ikke til "
        "dem lenger. Det skjer hvis .env er byttet ut eller laget på nytt."
    ) in synlig
    assert (
        "Har du den gamle .env, kan du legge den tilbake. Ellers må dokumentene "
        "slettes og CV-en lastes opp på nytt."
    ) in synlig
    assert "testmodus-banner" in html


@override_settings(TESTMODUS=False)
def test_ikke_banner_i_ki_modus(client):
    html = client.get(reverse("kjerne:dokumenter_uleselige")).content.decode("utf-8")
    assert "testmodus-banner" not in html


def test_tekstene_kommer_fra_meldinger(client):
    html = client.get(reverse("kjerne:dokumenter_uleselige")).content.decode("utf-8")
    assert meldinger.DOKUMENTER_ULESELIGE_ARSAK in html
    assert meldinger.DOKUMENTER_ULESELIGE_RAD in html


def test_siden_er_bare_for_lesing(client):
    assert client.post(reverse("kjerne:dokumenter_uleselige")).status_code == 405


def test_mellomvaren_slipper_andre_feil_gjennom():
    mellomvare = DekrypteringsfeilMellomvare(lambda request: HttpResponse())
    request = RequestFactory().get("/")
    assert mellomvare.process_exception(request, BrukerFeil("x")) is None
    assert mellomvare.process_exception(request, ValueError()) is None

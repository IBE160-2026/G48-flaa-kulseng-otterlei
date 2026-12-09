"""AD-20, E6 i story 1.2, issue #106: norsk side for CSRF-feil.

Når skjemaet har en utdatert eller manglende CSRF-nøkkel, viser Django
`kjerne.views.csrf_feil` (`CSRF_FAILURE_VIEW`) i stedet for den engelske
403-siden. Testene dekker matrisen i spec-en for #106: besøkende,
innlogget (topplinjen og «Logg ut» virker fra siden), to faner med Logg inn,
og at en gyldig nøkkel virker som før. Testklienten slår vanligvis av
CSRF-sjekken, så testene bruker `Client(enforce_csrf_checks=True)`.
Brukeren lages med `get_user_model()`, så kjerne ikke importerer kontoer
(AD-2).
"""

import re

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse

from kjerne import meldinger

pytestmark = pytest.mark.django_db

EPOST = "emma@eksempel.no"
PASSORD = "hemmelig1"

# Tekst fra Djangos egen side og fra `reason`, som aldri skal vises.
DJANGOS_TEKST = [
    "Forbidden",
    "CSRF",
    "verification failed",
    "checking failed",
    "cookie not set",
    "token missing",
]


def nokkel(html: str) -> str:
    return re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', html).group(1)


def main(html: str) -> str:
    return re.search(r"<main.*?</main>", html, flags=re.S).group(0)


def sjekk_norsk_side(respons) -> str:
    assert respons.status_code == 403
    assert "kjerne/csrf_feil.html" in [mal.name for mal in respons.templates]
    assert "base.html" in [mal.name for mal in respons.templates]
    html = respons.content.decode()
    assert f"<title>{meldinger.CSRF_FEIL_TITTEL} – Søknadshjelpen</title>" in html
    innhold = main(html)
    assert f"<h1>{meldinger.CSRF_FEIL_TITTEL}</h1>" in innhold
    assert f"<p>{meldinger.CSRF_FEIL_ARSAK}</p>" in innhold
    assert f"<p>{meldinger.CSRF_FEIL_RAD}</p>" in innhold
    assert f'<a href="{reverse("analyse:start")}">Tilbake til Søknadshjelpen</a>' in innhold
    for engelsk in DJANGOS_TEKST:
        assert engelsk not in html
    return html


@pytest.fixture
def emma():
    return get_user_model().objects.create_user(EPOST, password=PASSORD)


def test_innstillingen():
    assert settings.CSRF_FAILURE_VIEW == "kjerne.views.csrf_feil"


def test_tekstene_star_i_meldinger():
    assert meldinger.CSRF_FEIL_TITTEL == "Siden var for gammel"
    assert meldinger.CSRF_FEIL_ARSAK == (
        "Skjemaet ble ikke sendt. Det skjer for eksempel når du har logget inn i en annen fane."
    )
    assert meldinger.CSRF_FEIL_RAD == "Det du skrev inn, ble ikke lagret. Gå tilbake og prøv igjen."


def test_besokende_uten_nokkel_far_norsk_side(emma):
    client = Client(enforce_csrf_checks=True)
    respons = client.post(reverse("kontoer:logg_inn"), {"username": EPOST, "password": PASSORD})
    html = sjekk_norsk_side(respons)
    # Ingen innlogging, og topplinjen for besøkende.
    assert "_auth_user_id" not in client.session
    assert "Logg ut</button>" not in html


def test_besokende_med_feil_nokkel_far_norsk_side(emma):
    client = Client(enforce_csrf_checks=True)
    client.get(reverse("kontoer:logg_inn"))
    respons = client.post(
        reverse("kontoer:logg_inn"),
        {"username": EPOST, "password": PASSORD, "csrfmiddlewaretoken": "x" * 64},
    )
    sjekk_norsk_side(respons)
    assert "_auth_user_id" not in client.session


def test_to_faner_med_logg_inn(emma):
    # Logg inn er åpen i to faner. Innloggingen i den første lager en ny
    # nøkkel (rotate_token), så skjemaet i den andre fanen er utdatert.
    client = Client(enforce_csrf_checks=True)
    url = reverse("kontoer:logg_inn")
    fane_1 = nokkel(client.get(url).content.decode())
    fane_2 = nokkel(client.get(url).content.decode())
    data = {"username": EPOST, "password": PASSORD}

    respons = client.post(url, {**data, "csrfmiddlewaretoken": fane_1})
    assert respons.status_code == 302
    assert client.session["_auth_user_id"] == str(emma.pk)

    html = sjekk_norsk_side(client.post(url, {**data, "csrfmiddlewaretoken": fane_2}))
    # Brukeren er fortsatt logget inn fra den første fanen.
    assert "Logg ut</button>" in html
    assert client.session["_auth_user_id"] == str(emma.pk)


def test_innlogget_far_topplinjen_og_logg_ut_virker(emma):
    client = Client(enforce_csrf_checks=True)
    client.force_login(emma)

    # Et skjema som sletter noe, sendt uten gyldig nøkkel: ingenting slettes.
    respons = client.post(reverse("kontoer:slett_konto"), {"csrfmiddlewaretoken": "x" * 64})
    html = sjekk_norsk_side(respons)
    assert get_user_model().objects.filter(pk=emma.pk).exists()
    assert f'href="{reverse("kontoer:min_konto")}">Min konto</a>' in html
    # Siden viser ikke e-posten, så den trenger ikke never_cache.
    assert EPOST not in html

    # «Logg ut» i topplinjen på siden har en gyldig nøkkel.
    logg_ut = client.post(reverse("kontoer:logg_ut"), {"csrfmiddlewaretoken": nokkel(html)})
    assert logg_ut.status_code == 302
    assert logg_ut["Location"] == reverse("kontoer:logg_inn")
    assert "_auth_user_id" not in client.session


def test_fremmed_origin_far_norsk_side(emma):
    # Gyldig nøkkel, men Origin fra et annet nettsted («Origin checking failed»).
    client = Client(enforce_csrf_checks=True)
    url = reverse("kontoer:logg_inn")
    respons = client.post(
        url,
        {
            "username": EPOST,
            "password": PASSORD,
            "csrfmiddlewaretoken": nokkel(client.get(url).content.decode()),
        },
        HTTP_ORIGIN="http://annen.example",
    )
    sjekk_norsk_side(respons)
    assert "_auth_user_id" not in client.session


def test_gyldig_nokkel_virker_som_for(emma):
    client = Client(enforce_csrf_checks=True)
    url = reverse("kontoer:logg_inn")
    respons = client.post(
        url,
        {
            "username": EPOST,
            "password": PASSORD,
            "csrfmiddlewaretoken": nokkel(client.get(url).content.decode()),
        },
    )
    assert respons.status_code == 302
    assert client.session["_auth_user_id"] == str(emma.pk)

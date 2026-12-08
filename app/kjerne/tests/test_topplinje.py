"""FR-13, UX-DR3, AD-10: topplinjen for besøkende og innloggede.

Besøkende ser bare appnavnet. Innloggede ser lenken «Min konto» og knappen
«Logg ut» i et lite `POST`-skjema med CSRF-nøkkel. Appnavnet er ikke en
lenke før story 2.2. Brukeren lages med `get_user_model()`, så kjerne ikke
importerer kontoer (AD-2).
"""

import re

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse

pytestmark = pytest.mark.django_db


def topplinje(html: str) -> str:
    """Topplinjen, fra <div class="topplinje"> til slutten av <header>."""
    header = re.search(r"<header>(.*?)</header>", html, flags=re.S).group(1)
    return header[header.index('<div class="topplinje">'):]


def test_besokende_ser_bare_appnavnet(client):
    html = topplinje(client.get(reverse("kjerne:start")).content.decode())
    assert '<span class="topplinje-navn">Søknadshjelpen</span>' in html
    assert "Min konto" not in html
    assert "Logg ut" not in html
    assert "<form" not in html


def test_innloggede_ser_min_konto_og_logg_ut(client):
    bruker = get_user_model().objects.create_user("emma@eksempel.no", password="hemmelig1")
    client.force_login(bruker)

    html = topplinje(client.get(reverse("kjerne:start")).content.decode())
    assert '<span class="topplinje-navn">Søknadshjelpen</span>' in html
    assert f'<a class="topplinje-lenke" href="{reverse("kontoer:min_konto")}">Min konto</a>' in html

    skjema = re.search(r"<form[^>]*>.*?</form>", html, flags=re.S).group(0)
    assert 'method="post"' in skjema
    assert f'action="{reverse("kontoer:logg_ut")}"' in skjema
    assert 'name="csrfmiddlewaretoken"' in skjema
    assert '<button type="submit" class="topplinje-lenke lenkeknapp">Logg ut</button>' in skjema
    # Ingen hamburgermeny, og appnavnet er ikke en lenke ennå (story 2.2).
    assert "<details" not in html
    assert 'aria-expanded' not in html
    assert not re.search(r"<a[^>]*>Søknadshjelpen</a>", html)


def test_logg_ut_fra_topplinjen_logger_ut(client):
    bruker = get_user_model().objects.create_user("emma@eksempel.no", password="hemmelig1")
    client.force_login(bruker)
    respons = client.post(reverse("kontoer:logg_ut"), follow=True)
    html = respons.content.decode()
    assert respons.redirect_chain[-1][0] == reverse("kontoer:logg_inn")
    assert "Logg ut</button>" not in html


def test_logg_ut_virker_med_csrf_sjekk():
    # Testklienten slår vanligvis av CSRF-sjekken. Her brukes nøkkelen fra
    # skjemaet i topplinjen.
    client = Client(enforce_csrf_checks=True)
    bruker = get_user_model().objects.create_user("emma@eksempel.no", password="hemmelig1")
    client.force_login(bruker)

    html = topplinje(client.get(reverse("kjerne:start")).content.decode())
    nokkel = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', html).group(1)

    respons = client.post(reverse("kontoer:logg_ut"), {"csrfmiddlewaretoken": nokkel})
    assert respons.status_code == 302
    assert respons["Location"] == reverse("kontoer:logg_inn")
    assert "_auth_user_id" not in client.session

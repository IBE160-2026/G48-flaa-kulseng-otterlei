"""FR-13, UX-DR34, AD-10, AD-20: meldingen om utløpt økt (`UtloptOktMellomvare`).

Meldingen vises når nettleseren sender en `sessionid` som ikke finnes eller
er utløpt, og brukeren sendes til Logg inn. Den vises én gang. Uten øktkake,
etter vanlig utlogging og for svar som ikke går til Logg inn, vises ingen
melding. Brukeren lages med `get_user_model()`, så kjerne ikke importerer
kontoer (AD-2).
"""

from datetime import timedelta

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.sessions.models import Session
from django.urls import reverse
from django.utils import timezone

from kjerne import meldinger

pytestmark = pytest.mark.django_db


@pytest.fixture
def innlogget(client):
    bruker = get_user_model().objects.create_user("emma@eksempel.no", password="hemmelig1")
    client.force_login(bruker)
    return client


def test_okter_i_databasen_og_meldinger_i_kake_forst():
    # Mellomvaren regner med begge (se settings.py).
    assert settings.SESSION_ENGINE == "django.contrib.sessions.backends.db"
    assert settings.MESSAGE_STORAGE == "django.contrib.messages.storage.fallback.FallbackStorage"


def test_mellomvaren_star_rett_etter_meldingene():
    rekkefolge = settings.MIDDLEWARE
    melding = rekkefolge.index("django.contrib.messages.middleware.MessageMiddleware")
    assert rekkefolge[melding + 1] == "kjerne.mellomvare.UtloptOktMellomvare"


@pytest.mark.parametrize("metode", ["get", "post"])
def test_slettet_okt_gir_melding_en_gang(innlogget, metode):
    Session.objects.all().delete()

    respons = getattr(innlogget, metode)(reverse("kontoer:min_konto"))
    assert respons.status_code == 302
    assert respons["Location"].startswith(reverse("kontoer:logg_inn"))

    side = innlogget.get(respons["Location"])
    html = side.content.decode()
    assert side.status_code == 200
    assert '<div class="melding" role="status">' in html
    assert meldinger.OKT_UTLOPT in html

    # Én gang: neste visning av Logg inn har ingen melding.
    assert meldinger.OKT_UTLOPT not in innlogget.get(reverse("kontoer:logg_inn")).content.decode()


def test_utlopt_okt_gir_melding(innlogget):
    Session.objects.update(expire_date=timezone.now() - timedelta(seconds=1))

    respons = innlogget.get(reverse("kontoer:min_konto"), follow=True)
    assert meldinger.OKT_UTLOPT in respons.content.decode()


def test_ukjent_okt_i_nettleseren_gir_melding(client):
    client.cookies[settings.SESSION_COOKIE_NAME] = "finnes-ikke-i-databasen-1234"
    respons = client.get(reverse("kontoer:min_konto"), follow=True)
    assert meldinger.OKT_UTLOPT in respons.content.decode()


def test_uten_oktkake_ingen_melding(client):
    respons = client.get(reverse("kontoer:min_konto"), follow=True)
    html = respons.content.decode()
    assert respons.redirect_chain == [("/logg-inn/?next=/min-konto/", 302)]
    assert meldinger.OKT_UTLOPT not in html
    assert 'role="status"' not in html


def test_gyldig_okt_ingen_melding(innlogget):
    html = innlogget.get(reverse("kontoer:min_konto")).content.decode()
    assert meldinger.OKT_UTLOPT not in html


def test_etter_utlogging_ingen_melding(innlogget):
    innlogget.post(reverse("kontoer:logg_ut"))
    respons = innlogget.get(reverse("kontoer:min_konto"), follow=True)
    assert meldinger.OKT_UTLOPT not in respons.content.decode()


def test_utlopt_okt_pa_apen_side_gir_ingen_melding(innlogget):
    # Personvernsiden er åpen og sender ikke til Logg inn, så meldingen hører
    # ikke hjemme der.
    Session.objects.all().delete()
    html = innlogget.get(reverse("kontoer:personvern")).content.decode()
    assert meldinger.OKT_UTLOPT not in html
    assert meldinger.OKT_UTLOPT not in innlogget.get(reverse("kontoer:logg_inn")).content.decode()


def test_dod_oktkake_ved_innlogging_gir_ingen_melding(client):
    # Svaret på innloggingen sender til `/` og videre til steg 1, ikke til
    # Logg inn (story 2.2).
    get_user_model().objects.create_user("emma@eksempel.no", password="hemmelig1")
    client.cookies[settings.SESSION_COOKIE_NAME] = "finnes-ikke"
    respons = client.post(
        reverse("kontoer:logg_inn"),
        {"username": "emma@eksempel.no", "password": "hemmelig1"},
        follow=True,
    )
    assert respons.redirect_chain == [("/", 302), (reverse("dokumenter:cv"), 302)]
    assert meldinger.OKT_UTLOPT not in respons.content.decode()


def test_utlopt_okt_pa_start_gir_melding(innlogget):
    # `/` krever innlogging fra story 2.2, så en død økt sender til Logg inn.
    Session.objects.all().delete()
    respons = innlogget.get("/", follow=True)
    assert respons.redirect_chain == [("/logg-inn/?next=/", 302)]
    assert meldinger.OKT_UTLOPT in respons.content.decode()


def test_okt_som_ikke_kan_dekodes_gir_melding(innlogget):
    # For eksempel etter at SECRET_KEY er byttet (Ole i #101).
    Session.objects.update(session_data="kan-ikke-dekodes")

    respons = innlogget.get(reverse("kontoer:min_konto"), follow=True)
    assert respons.redirect_chain == [("/logg-inn/?next=/min-konto/", 302)]
    assert meldinger.OKT_UTLOPT in respons.content.decode()


def test_logg_ut_med_utlopt_okt_gir_ingen_melding(innlogget):
    # Brukeren valgte selv å logge ut (Ole i #101, funn E2 i spec-en for 1.2).
    Session.objects.all().delete()

    respons = innlogget.post(reverse("kontoer:logg_ut"), follow=True)
    assert respons.redirect_chain[0] == (reverse("kontoer:logg_inn"), 302)
    assert meldinger.OKT_UTLOPT not in respons.content.decode()


"""FR-17, NFR-2, UX-DR28, AD-2, AD-10, AD-11, AD-20: Slett konto.

Radene i matrisen i spec-en for story 1.4 som bare trenger `Bruker` og
økter: vis siden, slett med CSRF og melding, ikke innlogget, Avbryt, økt i
en annen nettleser, annen bruker, registrere på nytt, `PUT` gir 405, og
`no-store` for tilbakeknappen. Seksjonen «Slett konto» i Min konto testes
også her. Testene som trenger `CV` og `Analyse` (CASCADE, udekrypterbar CV
og e-posten som bytes i databasen), står i `app/tests/test_slett_konto_data.py`,
fordi kontoer ikke importerer andre apper (AD-2).
"""

import re

import pytest
from django.conf import settings
from django.contrib.sessions.models import Session
from django.test import Client
from django.urls import reverse

from kjerne import meldinger
from kontoer.models import Bruker

pytestmark = pytest.mark.django_db

EMAIL = "emma@eksempel.no"
PASSORD = "hemmelig1"
TEKST = "Er du sikker? Dette kan ikke angres. Kontoen din, CV-en og alt annet som er lagret, slettes."


@pytest.fixture
def url():
    return reverse("kontoer:slett_konto")


@pytest.fixture
def emma():
    return Bruker.objects.create_user(EMAIL, password=PASSORD)


@pytest.fixture
def jonas():
    return Bruker.objects.create_user("jonas@eksempel.no", password=PASSORD)


def tekst(html: str) -> str:
    return " ".join(re.sub(r"<[^>]+>", " ", html).split())


def main(html: str) -> str:
    return re.search(r"<main.*?</main>", html, flags=re.S).group(0)


def innlogget(client) -> bool:
    return "_auth_user_id" in client.session


def okter_for(bruker) -> list[Session]:
    return [
        okt
        for okt in Session.objects.all()
        if okt.get_decoded().get("_auth_user_id") == str(bruker.pk)
    ]


# Adressen og siden


def test_adressen():
    assert reverse("kontoer:slett_konto") == "/min-konto/slett-konto/"


def test_get_viser_bekreftelsessiden_og_sletter_ingenting(client, url, emma):
    client.force_login(emma)
    respons = client.get(url)
    assert respons.status_code == 200
    assert "felles/bekreftelse.html" in [mal.name for mal in respons.templates]

    html = respons.content.decode()
    assert "<title>Slett konto – Søknadshjelpen</title>" in html
    assert html.count("<h1") == 1
    assert "<h1>Slett konto</h1>" in html
    assert TEKST in tekst(main(html))
    assert '<form method="post" class="bekreftelse" data-en-gang>' in html
    assert 'class="knapp knapp--fare">Slett konto</button>' in html
    avbryt = reverse("kontoer:min_konto")
    assert f'<a class="knapp knapp--sekundaer" href="{avbryt}">Avbryt</a>' in html

    assert Bruker.objects.filter(pk=emma.pk).exists()
    assert innlogget(client)


def test_head_sletter_ingenting(client, url, emma):
    client.force_login(emma)
    assert client.head(url).status_code == 200
    assert Bruker.objects.filter(pk=emma.pk).exists()


def test_siden_sendes_ikke_med_cache(client, url, emma):
    client.force_login(emma)
    assert "no-store" in client.get(url)["Cache-Control"]


def test_min_konto_har_seksjonen_slett_konto_under_personverntekst(client, emma):
    client.force_login(emma)
    html = main(client.get(reverse("kontoer:min_konto")).content.decode())
    lenke = f'<a class="knapp knapp--sekundaer" href="{reverse("kontoer:slett_konto")}">Slett konto</a>'
    assert lenke in html
    assert "<h2>Slett konto</h2>" in html
    assert "Kontoen din og alt som er lagret, slettes for godt." in html
    # Under personverntekst, og rødt brukes bare på bekreftelsessiden (1B).
    # Overskriftene i personverntekst er h3 i Min konto (B7, issue #106).
    assert html.index("<h3>Slette dokumenter og konto</h3>") < html.index("<h2>Slett konto</h2>")
    assert "knapp--fare" not in html


# Slettingen


def test_post_med_csrf_sletter_kontoen_og_viser_melding(url, emma):
    client = Client(enforce_csrf_checks=True)
    client.force_login(emma)
    side = client.get(url).content.decode()
    token = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', side).group(1)

    respons = client.post(url, {"csrfmiddlewaretoken": token})
    assert respons.status_code == 302
    assert respons["Location"] == reverse("kontoer:logg_inn")
    assert not Bruker.objects.filter(pk=emma.pk).exists()
    assert okter_for(emma) == []
    assert not innlogget(client)

    html = client.get(respons["Location"]).content.decode()
    assert meldinger.KONTO_SLETTET in html
    assert meldinger.OKT_UTLOPT not in html


def test_post_med_follow_ender_pa_logg_inn_med_melding(client, url, emma):
    client.force_login(emma)
    respons = client.post(url, follow=True)
    assert respons.redirect_chain == [(reverse("kontoer:logg_inn"), 302)]
    assert "kontoer/logg_inn.html" in [mal.name for mal in respons.templates]
    assert meldinger.KONTO_SLETTET in respons.content.decode()
    assert not Bruker.objects.exists()


def test_post_uten_csrf_avvises(url, emma):
    client = Client(enforce_csrf_checks=True)
    client.force_login(emma)
    assert client.post(url).status_code == 403
    assert Bruker.objects.filter(pk=emma.pk).exists()


@pytest.mark.parametrize("metode", ["get", "post"])
def test_ikke_innlogget_sendes_til_logg_inn_med_next(client, url, emma, metode):
    respons = getattr(client, metode)(url)
    assert respons.status_code == 302
    assert respons["Location"] == f"{reverse('kontoer:logg_inn')}?next={url}"
    assert Bruker.objects.filter(pk=emma.pk).exists()


def test_avbryt_gar_til_min_konto_og_sletter_ingenting(client, url, emma):
    client.force_login(emma)
    html = client.get(url).content.decode()
    avbryt = re.search(r'<a class="knapp knapp--sekundaer" href="([^"]+)">Avbryt</a>', html).group(1)
    respons = client.get(avbryt)
    assert respons.status_code == 200
    assert "kontoer/min_konto.html" in [mal.name for mal in respons.templates]
    assert Bruker.objects.filter(pk=emma.pk).exists()
    assert innlogget(client)


@pytest.mark.parametrize("innlogget", [True, False])
def test_put_gir_405(client, url, emma, innlogget):
    # Metoden sjekkes før innloggingen (Ole i #104).
    if innlogget:
        client.force_login(emma)
    assert client.put(url).status_code == 405
    assert Bruker.objects.filter(pk=emma.pk).exists()


def test_feil_i_slettingen_ruller_tilbake_og_brukeren_er_fortsatt_innlogget(
    url, emma, monkeypatch
):
    nettleser_1, nettleser_2 = Client(), Client()
    nettleser_1.force_login(emma)
    nettleser_2.force_login(emma)
    nokler = [nettleser_1.session.session_key, nettleser_2.session.session_key]

    def feiler(self, *args, **kwargs):
        raise RuntimeError("sletting feilet")

    monkeypatch.setattr(Bruker, "delete", feiler)
    with pytest.raises(RuntimeError):
        nettleser_1.post(url)

    assert Bruker.objects.filter(pk=emma.pk).exists()
    for nokkel in nokler:
        assert Session.objects.filter(session_key=nokkel).exists()


def test_feil_i_slettingen_logger_ikke_ut_okten_i_minnet(client, emma, monkeypatch):
    # Med `logout` før slettingen ville økten i minnet vært tømt og brukeren
    # logget ut, selv om databasen ble rullet tilbake.
    from importlib import import_module

    from django.conf import settings
    from django.test import RequestFactory

    from kontoer import tjenester

    client.force_login(emma)
    nokkel = client.session.session_key
    request = RequestFactory().post("/")
    request.session = import_module(settings.SESSION_ENGINE).SessionStore(nokkel)
    request.user = emma

    def feiler(self, *args, **kwargs):
        raise RuntimeError("sletting feilet")

    monkeypatch.setattr(Bruker, "delete", feiler)
    with pytest.raises(RuntimeError):
        tjenester.slett_konto(request)

    assert request.user == emma
    assert request.session.session_key == nokkel
    assert request.session.get("_auth_user_id") == str(emma.pk)


def test_andre_post_etter_sletting_gir_ingen_melding_om_utlopt_okt(client, url, emma):
    # Dobbeltklikk eller to faner (Ole i #104): den andre forespørselen
    # kommer med en død økt.
    client.force_login(emma)
    gammel_okt = client.cookies[settings.SESSION_COOKIE_NAME].value
    client.post(url)

    client.cookies[settings.SESSION_COOKIE_NAME] = gammel_okt
    respons = client.post(url, follow=True)
    assert respons.redirect_chain[0] == (f"{reverse('kontoer:logg_inn')}?next={url}", 302)
    assert meldinger.OKT_UTLOPT not in respons.content.decode()


def test_bekreftelsen_kan_bare_sendes_en_gang(client, url, emma):
    # skjema.js stopper en ny innsending av skjemaer med data-en-gang.
    client.force_login(emma)
    html = client.get(url).content.decode()
    assert '<form method="post" class="bekreftelse" data-en-gang>' in html


def test_innlogging_etter_sletting_feiler(client, url, emma):
    client.force_login(emma)
    client.post(url)

    respons = client.post(reverse("kontoer:logg_inn"), {"username": EMAIL, "password": PASSORD})
    assert respons.status_code == 200
    assert meldinger.INNLOGGING_FEILET in respons.content.decode()
    assert not innlogget(client)


# Øktene, andre brukere og e-posten etterpå


def test_okt_i_en_annen_nettleser_logges_ut(url, emma):
    nettleser_1, nettleser_2 = Client(), Client()
    nettleser_1.force_login(emma)
    nettleser_2.force_login(emma)
    assert len(okter_for(emma)) == 2

    nettleser_1.post(url)

    assert okter_for(emma) == []
    assert not Session.objects.filter(session_key=nettleser_2.session.session_key).exists()
    respons = nettleser_2.get(reverse("kontoer:min_konto"))
    assert respons.status_code == 302
    assert respons["Location"].startswith(reverse("kontoer:logg_inn"))


def test_annen_bruker_og_oktene_hennes_finnes_fortsatt(url, emma, jonas):
    emmas, jonas_nettleser = Client(), Client()
    emmas.force_login(emma)
    jonas_nettleser.force_login(jonas)

    emmas.post(url)

    assert not Bruker.objects.filter(pk=emma.pk).exists()
    assert Bruker.objects.filter(pk=jonas.pk).exists()
    assert len(okter_for(jonas)) == 1
    assert jonas_nettleser.get(reverse("kontoer:min_konto")).status_code == 200


def test_eposten_kan_registreres_pa_nytt(client, url, emma):
    client.force_login(emma)
    client.post(url)

    respons = client.post(
        reverse("kontoer:registrer"),
        {"email": EMAIL, "passord": "nyttpassord", "personvern": "on"},
    )
    assert respons.status_code == 302
    ny = Bruker.objects.get(email=EMAIL)
    assert ny.pk != emma.pk

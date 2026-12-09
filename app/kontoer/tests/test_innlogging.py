"""FR-13, FR-14, AD-2, AD-10, AD-11, AD-20: Logg inn og Logg ut.

Hele matrisen i spec-en for story 1.2: skjemaet, riktig innlogging, e-post
med mellomrom og store bokstaver (#60), `next` (også en ekstern adresse),
lik melding for feil passord og ukjent e-post, innlogget bruker på Logg inn,
utlogging bare med `POST`, Min konto uten innlogging og `no-store` for
tilbakeknappen. Meldingen om utløpt økt testes i
`kjerne/tests/test_utlopt_okt.py`, og topplinjen i
`kjerne/tests/test_topplinje.py`.
"""

import re

import pytest
from django.conf import settings
from django.shortcuts import resolve_url
from django.urls import reverse

from kjerne import meldinger
from kontoer.models import Bruker

pytestmark = pytest.mark.django_db

EMAIL = "emma@eksempel.no"
PASSORD = "hemmelig1"


@pytest.fixture
def url():
    return reverse("kontoer:logg_inn")


@pytest.fixture
def emma():
    return Bruker.objects.create_user(EMAIL, password=PASSORD)


def logg_inn(client, url, email=EMAIL, passord=PASSORD, **ekstra):
    return client.post(url, {"username": email, "password": passord, **ekstra})


def input_tag(html: str, navn: str) -> str:
    return re.search(rf'<input[^>]*name="{navn}"[^>]*>', html).group(0)


def oppsummering(html: str) -> str:
    blokk = re.search(r'<div class="feiloppsummering".*?</div>', html, flags=re.S)
    return blokk.group(0) if blokk else ""


def innlogget(client) -> bool:
    return "_auth_user_id" in client.session


# Adressene og innstillingene


def test_adressene():
    assert reverse("kontoer:logg_inn") == "/logg-inn/"
    assert reverse("kontoer:logg_ut") == "/logg-ut/"


def test_innstillingene_for_innlogging():
    assert resolve_url(settings.LOGIN_URL) == "/logg-inn/"
    # Fra story 2.2 går brukeren til `/`, som sender videre til steget sitt.
    assert resolve_url(settings.LOGIN_REDIRECT_URL) == "/"
    assert resolve_url(settings.LOGOUT_REDIRECT_URL) == "/logg-inn/"


# Skjemaet


def test_skjemaet_har_feltene_knappen_og_lenken(client, url):
    respons = client.get(url)
    html = respons.content.decode()
    assert respons.status_code == 200

    email = input_tag(html, "username")
    assert 'type="email"' in email
    assert 'autocomplete="email"' in email
    assert '<label for="id_username">E-post</label>' in html

    passord = input_tag(html, "password")
    assert 'type="password"' in passord
    assert 'autocomplete="current-password"' in passord
    assert '<label for="id_password">Passord</label>' in html

    assert re.search(r'<button type="submit" class="knapp knapp--hoved">Logg inn</button>', html)
    assert "<title>Logg inn – Søknadshjelpen</title>" in html
    assert "<h1>Logg inn</h1>" in html
    # Bare «Registrer deg» er lenke, ikke hele setningen (issue #106).
    assert (
        f'<p>Har du ikke en konto? <a href="{reverse("kontoer:registrer")}">Registrer deg</a></p>'
        in html
    )
    assert "kontoer/logg_inn.html" in [mal.name for mal in respons.templates]
    assert "felles/felt.html" in [mal.name for mal in respons.templates]


def test_logg_inn_sendes_ikke_med_cache(client, url):
    assert "no-store" in client.get(url)["Cache-Control"]


def test_ingen_melding_uten_okt(client, url):
    # Uten øktkake vises ingen melding om utløpt økt.
    html = client.get(url).content.decode()
    assert meldinger.OKT_UTLOPT not in html
    assert 'role="status"' not in html


# Riktig innlogging


def test_riktig_epost_og_passord_logger_inn_og_sender_til_steg_1(client, url, emma):
    respons = logg_inn(client, url)
    assert respons.status_code == 302
    assert respons["Location"] == "/"
    assert int(client.session["_auth_user_id"]) == emma.pk

    respons = client.get(respons["Location"], follow=True)
    assert respons.redirect_chain == [(reverse("dokumenter:cv"), 302)]
    html = respons.content.decode()
    assert f'href="{reverse("kontoer:min_konto")}">Min konto</a>' in html
    assert ">Logg ut</button>" in html


def test_epost_med_mellomrom_og_store_bokstaver_logger_inn(client, url, emma):
    # Issue #60: e-posten normaliseres også ved innlogging (AD-11).
    respons = logg_inn(client, url, email="  Emma@Eksempel.NO ")
    assert respons.status_code == 302
    assert int(client.session["_auth_user_id"]) == emma.pk


# next


def test_next_med_trygg_adresse(client, emma):
    url = reverse("kontoer:logg_inn") + "?next=" + reverse("kontoer:min_konto")
    html = client.get(url).content.decode()
    assert '<input type="hidden" name="next" value="/min-konto/">' in html

    respons = logg_inn(client, url, next=reverse("kontoer:min_konto"))
    assert respons["Location"] == "/min-konto/"


def test_next_med_personvern(client, url, emma):
    respons = logg_inn(client, url, next=reverse("kontoer:personvern"))
    assert respons["Location"] == "/personvern/"


def test_ekstern_next_ignoreres(client, emma):
    url = reverse("kontoer:logg_inn") + "?next=https://annen.no/"
    html = client.get(url).content.decode()
    assert "annen.no" not in html

    respons = logg_inn(client, url, next="https://annen.no/")
    assert respons.status_code == 302
    assert respons["Location"] == "/"


# Feil


@pytest.mark.parametrize(
    ("email", "passord"),
    [(EMAIL, "feil-passord"), ("jonas@eksempel.no", PASSORD)],
    ids=["feil-passord", "ukjent-epost"],
)
def test_feil_gir_samme_melding_og_ingen_innlogging(client, url, emma, email, passord):
    respons = logg_inn(client, url, email=email, passord=passord)
    html = respons.content.decode()

    assert respons.status_code == 200
    assert not innlogget(client)
    assert f"<li>{meldinger.INNLOGGING_FEILET}</li>" in oppsummering(html)
    assert re.search(r"<title>Feil: Logg inn", html)
    # Passordet fylles aldri inn igjen, men e-posten står i feltet.
    assert passord not in html
    assert "value=" not in input_tag(html, "password")
    assert f'value="{email}"' in input_tag(html, "username")


def test_feil_passord_og_ukjent_epost_gir_lik_side(client, url, emma):
    def feil(email, passord):
        html = logg_inn(client, url, email=email, passord=passord).content.decode()
        # Det eneste som skiller, er e-posten i feltet og CSRF-nøkkelen.
        html = html.replace(email, "EPOST")
        return re.sub(r'name="csrfmiddlewaretoken" value="[^"]+"', "", html)

    assert feil(EMAIL, "feil-passord") == feil("jonas@eksempel.no", PASSORD)


def test_deaktivert_konto_gir_samme_melding(client, url, emma):
    emma.is_active = False
    emma.save()
    respons = logg_inn(client, url)
    assert respons.status_code == 200
    assert meldinger.INNLOGGING_FEILET in oppsummering(respons.content.decode())
    assert not innlogget(client)


# Innlogget bruker på Logg inn


def test_innlogget_bruker_sendes_til_start(client, url, emma):
    client.force_login(emma)
    respons = client.get(url)
    assert respons.status_code == 302
    assert respons["Location"] == "/"


def test_innlogget_bruker_med_next_til_logg_inn_gir_ingen_lokke(client, url, emma):
    # LoginView ville gitt ValueError (500) for next lik Logg inn selv.
    client.force_login(emma)
    respons = client.get(url + "?next=" + url)
    assert respons.status_code == 302
    assert respons["Location"] == "/"


def test_logg_inn_godtar_ikke_put(client, url):
    assert client.put(url).status_code == 405


# Logg ut


def test_logg_ut_med_post(client, emma):
    client.force_login(emma)
    respons = client.post(reverse("kontoer:logg_ut"))
    assert respons.status_code == 302
    assert respons["Location"] == reverse("kontoer:logg_inn")
    assert not innlogget(client)


def test_logg_ut_med_get_gir_405_og_brukeren_er_fortsatt_innlogget(client, emma):
    client.force_login(emma)
    respons = client.get(reverse("kontoer:logg_ut"))
    assert respons.status_code == 405
    assert innlogget(client)


def test_etter_utlogging_krever_min_konto_innlogging(client, emma):
    client.force_login(emma)
    client.post(reverse("kontoer:logg_ut"))
    respons = client.get(reverse("kontoer:min_konto"))
    assert respons.status_code == 302
    assert respons["Location"] == "/logg-inn/?next=/min-konto/"
    # Vanlig utlogging er ikke en utløpt økt.
    side = client.get(respons["Location"]).content.decode()
    assert meldinger.OKT_UTLOPT not in side


# Min konto uten innlogging og tilbakeknappen


def test_min_konto_uten_innlogging_sender_til_logg_inn_med_next(client):
    respons = client.get(reverse("kontoer:min_konto"))
    assert respons.status_code == 302
    assert respons["Location"] == "/logg-inn/?next=/min-konto/"


def test_min_konto_sendes_ikke_med_cache(client, emma):
    client.force_login(emma)
    assert "no-store" in client.get(reverse("kontoer:min_konto"))["Cache-Control"]

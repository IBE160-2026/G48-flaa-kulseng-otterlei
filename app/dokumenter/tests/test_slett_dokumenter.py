"""FR-16, NFR-2, SM-9, UX-DR28, UX-DR34, AD-2, AD-9, AD-10, AD-19: «Slett mine dokumenter» på `/min-konto/slett-dokumenter/`.

Matrisen i spec-en for story 2.5 gjennom viewet: seksjonen i Min konto,
bekreftelsessiden (`GET` og `HEAD` sletter ingenting), slettingen med
Post/Redirect/Get til steg 1 og «Dokumentene dine er slettet.» over
opplastingen, `POST` uten CV og to ganger etter hverandre (#63 E12), en CV
som ikke kan dekrypteres, to brukere, knappen på siden for
dekrypteringsfeil for innloggede og ikke for besøkende, ikke innlogget,
`PUT` (også uten innlogging), CSRF og `never_cache`. Kontoen beholdes, og
brukeren er fortsatt innlogget. At `Analyse`, `Brev` og `CVForbedring`
slettes med, testes i `analyse/tests/test_slett_dokumenter.py`, fordi
`dokumenter` ikke importerer `analyse` (AD-2). Testene logger inn med
`force_login`.
"""

import re
from pathlib import Path

import pytest
from cryptography.fernet import Fernet
from django.conf import settings
from django.test import Client, override_settings
from django.urls import reverse

from dokumenter.models import CV
from dokumenter.tjenester import lagre_cv
from kjerne import meldinger
from kontoer.models import Bruker

pytestmark = pytest.mark.django_db

B_TXT = (Path(settings.EKSEMPLER_DIR) / "B" / "cv.txt").read_bytes()
URL = "/min-konto/slett-dokumenter/"
TEKST = "Er du sikker? CV-en, annonsen og resultatet slettes, og det kan ikke angres. Kontoen din beholdes."
LENKE = f'<a class="knapp knapp--sekundaer" href="{URL}">Slett mine dokumenter</a>'


@pytest.fixture
def emma():
    return Bruker.objects.create_user("emma@eksempel.no", "hemmelig1")


@pytest.fixture
def jonas():
    return Bruker.objects.create_user("jonas@eksempel.no", "hemmelig1")


@pytest.fixture
def innlogget(client, emma):
    client.force_login(emma)
    return client


def tekst(html: str) -> str:
    return " ".join(re.sub(r"<[^>]+>", " ", html).split())


def main(html: str) -> str:
    return re.search(r"<main.*?</main>", html, flags=re.S).group(0)


def er_innlogget(client, bruker) -> bool:
    return client.session.get("_auth_user_id") == str(bruker.pk)


# Adressen og Min konto


def test_adressen():
    assert reverse("dokumenter:slett_dokumenter") == URL


def test_min_konto_har_seksjonen_over_slett_konto(innlogget):
    html = main(innlogget.get(reverse("kontoer:min_konto")).content.decode())
    assert "<h2>Slett mine dokumenter</h2>" in html
    assert "CV-en, annonsen og resultatet slettes, men kontoen beholdes." in html
    assert LENKE in html
    assert html.index("<h2>Slett mine dokumenter</h2>") < html.index("<h2>Slett konto</h2>")
    # Rødt brukes bare på bekreftelsessiden (UX-DR28).
    assert "knapp--fare" not in html


# Bekreftelsessiden


def test_get_viser_bekreftelsessiden_og_sletter_ingenting(innlogget, emma):
    lagre_cv(emma, "cv.txt", B_TXT)
    respons = innlogget.get(URL)
    assert respons.status_code == 200
    maler = [mal.name for mal in respons.templates]
    assert "dokumenter/slett_dokumenter.html" in maler
    assert "felles/bekreftelse.html" in maler

    html = respons.content.decode()
    assert "<title>Slett mine dokumenter – Søknadshjelpen</title>" in html
    assert html.count("<h1") == 1
    assert "<h1>Slett mine dokumenter</h1>" in html
    assert TEKST in tekst(main(html))
    assert meldinger.DOKUMENTER_SLETT_BEKREFTELSE == TEKST
    assert '<form method="post" class="bekreftelse" data-en-gang>' in html
    assert 'class="knapp knapp--fare">Slett mine dokumenter</button>' in html
    avbryt = reverse("kontoer:min_konto")
    assert f'<a class="knapp knapp--sekundaer" href="{avbryt}">Avbryt</a>' in html

    assert CV.objects.filter(bruker=emma).exists()


def test_head_sletter_ingenting(innlogget, emma):
    lagre_cv(emma, "cv.txt", B_TXT)
    assert innlogget.head(URL).status_code == 200
    assert CV.objects.filter(bruker=emma).exists()


def test_avbryt_gar_til_min_konto_og_sletter_ingenting(innlogget, emma):
    lagre_cv(emma, "cv.txt", B_TXT)
    html = innlogget.get(URL).content.decode()
    avbryt = re.search(r'<a class="knapp knapp--sekundaer" href="([^"]+)">Avbryt</a>', html).group(1)
    respons = innlogget.get(avbryt)
    assert respons.status_code == 200
    assert "kontoer/min_konto.html" in [mal.name for mal in respons.templates]
    assert CV.objects.filter(bruker=emma).exists()


def test_sendes_ikke_med_cache(innlogget):
    assert "no-store" in innlogget.get(URL)["Cache-Control"]
    assert "no-store" in innlogget.post(URL)["Cache-Control"]


# Slettingen


def test_post_med_csrf_sletter_cv_en_og_viser_melding_i_steg_1(emma):
    client = Client(enforce_csrf_checks=True)
    client.force_login(emma)
    lagre_cv(emma, "cv.txt", B_TXT)
    side = client.get(URL).content.decode()
    token = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', side).group(1)

    respons = client.post(URL, {"csrfmiddlewaretoken": token})
    assert respons.status_code == 302
    assert respons["Location"] == reverse("dokumenter:cv")
    assert not CV.objects.filter(bruker=emma).exists()
    # Kontoen finnes, og brukeren er fortsatt innlogget.
    assert Bruker.objects.filter(pk=emma.pk).exists()
    assert er_innlogget(client, emma)

    html = main(client.get(respons["Location"]).content.decode())
    assert meldinger.DOKUMENTER_SLETTET in html
    # Meldingen står over opplastingen.
    assert "<h1>Hvilken CV vil du bruke?</h1>" in html
    assert html.index(meldinger.DOKUMENTER_SLETTET) < html.index("<h1>Hvilken CV vil du bruke?</h1>")


def test_post_uten_csrf_avvises(emma):
    client = Client(enforce_csrf_checks=True)
    client.force_login(emma)
    lagre_cv(emma, "cv.txt", B_TXT)
    assert client.post(URL).status_code == 403
    assert CV.objects.filter(bruker=emma).exists()


def test_meldingen_vises_bare_en_gang(innlogget, emma):
    lagre_cv(emma, "cv.txt", B_TXT)
    respons = innlogget.post(URL, follow=True)
    assert respons.redirect_chain == [(reverse("dokumenter:cv"), 302)]
    assert meldinger.DOKUMENTER_SLETTET in respons.content.decode()
    assert meldinger.DOKUMENTER_SLETTET not in innlogget.get(reverse("dokumenter:cv")).content.decode()


@pytest.mark.parametrize("ganger", [1, 2], ids=["uten CV", "to ganger"])
def test_post_uten_cv_eller_to_ganger_gir_samme_svar(innlogget, emma, ganger):
    # #63 E12: dobbeltklikk eller to faner gir ingen 404 eller 500.
    # To POST-er før neste GET gir meldingen bare én gang.
    if ganger == 2:
        lagre_cv(emma, "cv.txt", B_TXT)
        innlogget.post(URL)
    respons = innlogget.post(URL)
    assert respons.status_code == 302
    assert respons["Location"] == reverse("dokumenter:cv")
    html = innlogget.get(respons["Location"]).content.decode()
    assert html.count(meldinger.DOKUMENTER_SLETTET) == 1
    assert not CV.objects.exists()
    assert er_innlogget(innlogget, emma)


def test_cv_som_ikke_kan_dekrypteres_kan_slettes(innlogget, emma):
    # CV-en er lagret med en annen nøkkel, for eksempel fordi .env er byttet (AD-9).
    with override_settings(KRYPTERINGSNOKKEL=Fernet.generate_key().decode("ascii")):
        lagre_cv(emma, "cv.txt", B_TXT)

    respons = innlogget.get(reverse("dokumenter:cv"))
    assert respons["Location"] == reverse("kjerne:dokumenter_uleselige")
    assert innlogget.get(URL).status_code == 200

    respons = innlogget.post(URL)
    assert respons.status_code == 302
    assert respons["Location"] == reverse("dokumenter:cv")

    respons = innlogget.get(reverse("dokumenter:cv"))
    assert respons.status_code == 200
    html = respons.content.decode()
    assert "<h1>Hvilken CV vil du bruke?</h1>" in html
    assert meldinger.DOKUMENTER_SLETTET in html
    assert not CV.objects.exists()


def test_to_brukere_sletter_bare_sin_egen_cv(innlogget, emma, jonas):
    lagre_cv(emma, "cv.txt", B_TXT)
    jonas_cv = lagre_cv(jonas, "jonas.txt", B_TXT)
    innlogget.post(URL)
    assert list(CV.objects.values_list("pk", flat=True)) == [jonas_cv.pk]
    assert CV.objects.get(bruker=jonas).filnavn == "jonas.txt"


# Siden for dekrypteringsfeil


def test_siden_for_dekrypteringsfeil_har_knappen_for_innloggede(innlogget):
    html = main(innlogget.get(reverse("kjerne:dokumenter_uleselige")).content.decode())
    assert LENKE in html


def test_siden_for_dekrypteringsfeil_har_ingen_knapp_for_besokende(client):
    html = client.get(reverse("kjerne:dokumenter_uleselige")).content.decode()
    assert URL not in html
    assert "Slett mine dokumenter" not in html


# Tilgang og metoder


@pytest.mark.parametrize("metode", ["get", "post"])
def test_ikke_innlogget_sendes_til_logg_inn_og_ingenting_slettes(client, emma, metode):
    lagre_cv(emma, "cv.txt", B_TXT)
    respons = getattr(client, metode)(URL)
    assert respons.status_code == 302
    assert respons["Location"] == f"{reverse('kontoer:logg_inn')}?next={URL}"
    assert CV.objects.filter(bruker=emma).exists()


@pytest.mark.parametrize("med_innlogging", [True, False])
def test_put_gir_405(client, emma, med_innlogging):
    # Metoden sjekkes før innloggingen.
    lagre_cv(emma, "cv.txt", B_TXT)
    if med_innlogging:
        client.force_login(emma)
    assert client.put(URL).status_code == 405
    assert CV.objects.filter(bruker=emma).exists()

"""NFR-4, NFR-8, UX-DR27, AD-5, AD-10, AD-15: Min konto med personverninformasjon.

Story 1.3: Min konto viser e-posten til den som er logget inn, aldri e-posten
til en annen bruker (også når to brukere logger inn etter hverandre i samme
nettleser), og hele personverntekst fra maldelen
`templates/kontoer/personvern.html` under e-posten. Teksten står bare i
maldelen. I Min konto står teksten under en egen h2 «Personvern», og
overskriftene i maldelen er h3. Personvernsiden har dem fortsatt som h2 (B7,
issue #106). At Min konto krever innlogging og har `no-store`, testes i
`test_registrering.py` og `test_innlogging.py`.
"""

import re

import pytest
from django.template.loader import render_to_string
from django.urls import reverse

from kontoer.models import Bruker

pytestmark = pytest.mark.django_db

PASSORD = "hemmelig1"


def tekst(html: str) -> str:
    """Synlig tekst, med mellomrom slått sammen."""
    return " ".join(re.sub(r"<[^>]+>", " ", html).split())


def main(html: str) -> str:
    return re.search(r"<main.*?</main>", html, flags=re.S).group(0)


@pytest.fixture
def emma():
    return Bruker.objects.create_user("emma@eksempel.no", password=PASSORD)


@pytest.fixture
def jonas():
    return Bruker.objects.create_user("jonas@eksempel.no", password=PASSORD)


def test_to_brukere_etter_hverandre_ser_bare_sin_egen_epost(client, emma, jonas):
    # Samme nettleser: Emma logger ut og Jonas logger inn (AD-10).
    client.force_login(emma)
    html = client.get(reverse("kontoer:min_konto")).content.decode()
    assert "emma@eksempel.no" in html
    assert "jonas@eksempel.no" not in html

    client.post(reverse("kontoer:logg_ut"))
    assert "_auth_user_id" not in client.session
    respons = client.post(
        reverse("kontoer:logg_inn"),
        {"username": "jonas@eksempel.no", "password": PASSORD},
    )
    assert respons.status_code == 302
    html = client.get(reverse("kontoer:min_konto")).content.decode()
    assert "jonas@eksempel.no" in html
    assert "emma@eksempel.no" not in html


def test_min_konto_viser_hele_personverntekst_under_eposten(client, emma):
    client.force_login(emma)
    respons = client.get(reverse("kontoer:min_konto"))
    assert respons.status_code == 200
    assert "kontoer/personvern.html" in [mal.name for mal in respons.templates]

    side = tekst(main(respons.content.decode()))
    maldel = tekst(render_to_string("kontoer/personvern.html"))
    assert maldel
    assert maldel in side
    assert "Claude fra Anthropic" in side
    # E-posten står før personverntekst.
    assert side.index("emma@eksempel.no") < side.index(maldel)


def test_personverntekst_skrives_ikke_pa_nytt_i_malen_for_min_konto(client, emma):
    # Teksten fra maldelen og hver overskrift i den står bare én gang (AD-15).
    client.force_login(emma)
    html = main(client.get(reverse("kontoer:min_konto")).content.decode())
    maldel_html = render_to_string("kontoer/personvern.html", {"overskriftsniva": "h3"})
    maldel = tekst(maldel_html)
    assert tekst(html).count(maldel) == 1
    overskrifter = re.findall(r"<h3>.*?</h3>", maldel_html)
    assert overskrifter
    for overskrift in overskrifter:
        assert html.count(overskrift) == 1


def overskrifter(html: str) -> list[tuple[str, str]]:
    """Overskriftene i rekkefølge, som (nivå, tekst), slik en skjermleser lister dem."""
    return re.findall(r"<(h[1-6])[^>]*>(.*?)</\1>", html)


OVERSKRIFTENE_I_PERSONVERNTEKST = [
    "Hva appen lagrer",
    "Hvor lenge det lagres",
    "Hva som sendes til KI-tjenesten",
    "Navn og kontaktinformasjon i CV-en",
    "Slette dokumenter og konto",
]


def test_min_konto_har_personvern_som_h2_og_teksten_som_h3_under(client, emma):
    # B7 (issue #106): de fem overskriftene fra personverntekst står som h3
    # rett under h2 «Personvern», før neste h2.
    client.force_login(emma)
    html = main(client.get(reverse("kontoer:min_konto")).content.decode())
    liste = overskrifter(html)
    start = liste.index(("h2", "Personvern"))
    assert liste[0] == ("h1", "Min konto")
    assert liste[start + 1 : start + 6] == [("h3", t) for t in OVERSKRIFTENE_I_PERSONVERNTEKST]
    assert liste[start + 6][0] == "h2"
    assert [t for n, t in liste if n == "h3"] == OVERSKRIFTENE_I_PERSONVERNTEKST


def test_personvernsiden_har_fortsatt_h2(client):
    html = main(client.get(reverse("kontoer:personvern")).content.decode())
    assert overskrifter(html) == [("h1", "Personvern")] + [
        ("h2", t) for t in OVERSKRIFTENE_I_PERSONVERNTEKST
    ]

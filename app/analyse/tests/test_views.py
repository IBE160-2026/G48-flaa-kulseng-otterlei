"""FR-2, FR-13, FR-14, AD-8, AD-10, AD-22, UX-DR11, UX-DR35: `/` sender brukeren til steget sitt, og varselet i steg 1.

Besøkende går til Logg inn med `next=/`. Innloggede går til steg 1 (`/cv/`)
når `siste_steg` er 1 eller 2, og ellers til stien for steget i
`kjerne.fremdrift.STEG`. Etter innlogging og registrering havner brukeren
derfor i steg 1. `/` har `never_cache` og godtar bare `GET` og `HEAD`.
Story 2.3: steg 1 viser «Dette erstatter analysen og utkastet du har nå.»
rett over knapperaden når en `Analyse` finnes, også når den rettede teksten
har feil, men ikke ved «Last opp ny». Endret tekst sletter analysen, og
uendret tekst beholder den. Testene står her, fordi `dokumenter` ikke
importerer `analyse` (AD-2). Testene logger inn med `force_login`.
"""

import re

import pytest
from django.urls import reverse

from analyse.models import Analyse, Brev
from dokumenter.models import CV
from kjerne import meldinger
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


# Story 2.3: varselet i steg 1 når en analyse finnes (UX-DR11, AD-8)

VARSEL = re.compile(
    r"<p>" + re.escape(meldinger.ANALYSEN_ERSTATTES) + r'</p>\s*<div class="knapperad">'
)


def test_varselet_star_over_knapperaden_nar_analysen_finnes(innlogget, emma):
    cv = CV.objects.create(bruker=emma, filnavn="cv.txt", fil=b"CV", tekst="CV")
    Analyse.objects.create(cv=cv)
    html = innlogget.get("/cv/").content.decode()
    assert "<h1>Vil du bruke cv.txt?</h1>" in html
    assert len(VARSEL.findall(html)) == 1
    # Rett over «Bruk denne og gå videre»
    knapperad = html[html.index(meldinger.ANALYSEN_ERSTATTES) :]
    assert knapperad.index("Bruk denne og gå videre") < knapperad.index("</form>")


def test_ingen_varsel_uten_analyse(innlogget, emma):
    CV.objects.create(bruker=emma, filnavn="cv.txt", fil=b"CV", tekst="CV")
    assert meldinger.ANALYSEN_ERSTATTES not in innlogget.get("/cv/").content.decode()


def test_ingen_varsel_ved_last_opp_ny(innlogget, emma):
    cv = CV.objects.create(bruker=emma, filnavn="cv.txt", fil=b"CV", tekst="CV")
    Analyse.objects.create(cv=cv)
    assert meldinger.ANALYSEN_ERSTATTES not in innlogget.get("/cv/?ny=1").content.decode()


def test_varselet_star_ogsa_ved_feil_i_rettet_tekst(innlogget, emma):
    cv = CV.objects.create(bruker=emma, filnavn="cv.txt", fil=b"CV", tekst="CV")
    Analyse.objects.create(cv=cv)
    respons = innlogget.post("/cv/tekst/", {"tekst": "  "})
    assert respons.status_code == 200
    assert VARSEL.search(respons.content.decode())
    assert Analyse.objects.exists()


def test_endret_tekst_sletter_analysen_og_varselet_forsvinner(innlogget, emma):
    cv = CV.objects.create(bruker=emma, filnavn="cv.txt", fil=b"CV", tekst="CV")
    Brev.objects.create(analyse=Analyse.objects.create(cv=cv))
    respons = innlogget.post("/cv/tekst/", {"tekst": "CV med rettet tekst"})
    assert respons["Location"] == "/cv/"
    assert not Analyse.objects.exists()
    assert not Brev.objects.exists()
    html = innlogget.get("/cv/").content.decode()
    assert meldinger.CV_TEKST_LAGRET in html
    assert meldinger.ANALYSEN_ERSTATTES not in html


def test_uendret_tekst_beholder_analysen(innlogget, emma):
    cv = CV.objects.create(bruker=emma, filnavn="cv.txt", fil=b"CV", tekst="CV")
    Analyse.objects.create(cv=cv)
    respons = innlogget.post("/cv/tekst/", {"tekst": "CV\r\n"})
    assert respons["Location"] == "/cv/"
    assert Analyse.objects.exists()


def test_appnavnet_i_topplinjen_lenker_til_start(innlogget):
    html = innlogget.get("/cv/").content.decode()
    assert '<a class="topplinje-navn topplinje-lenke" href="/">Søknadshjelpen</a>' in html

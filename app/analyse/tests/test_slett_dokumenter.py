"""FR-16, NFR-2, SM-9, AD-2, AD-8, AD-9: «Slett mine dokumenter» sletter hele kjeden, men beholder kontoen.

Radene i matrisen i spec-en for story 2.5 som trenger `Analyse`, `Brev` og
`CVForbedring`: `dokumenter.tjenester.slett_cv` og `POST
/min-konto/slett-dokumenter/` sletter CV-en, og `CASCADE` tar resten. Kontoen
finnes, brukeren er innlogget, og neste besøk på `/cv/` viser opplastingen.
En annen brukers CV og analyse blir stående. Radene sjekkes med `pk`, så
en rad som har mistet koblingen, ikke slipper gjennom. SM-9/AD-19: de
krypterte bytene i CV-raden finnes ikke i databasefila etter slettingen
(`secure_delete`), med hjelperen fra testen av Slett konto. Testene står
her, fordi `dokumenter` ikke importerer `analyse` (AD-2).
"""

import pytest
from django.db import connection
from django.urls import reverse

from analyse.models import Analyse, Brev, CVForbedring
from analyse.tjenester import siste_steg
from dokumenter.models import CV
from dokumenter.tjenester import slett_cv
from kjerne import meldinger
from kontoer.models import Bruker
from tests.test_slett_konto_data import databasen_som_bytes

pytestmark = pytest.mark.django_db

URL = "/min-konto/slett-dokumenter/"


@pytest.fixture
def emma():
    return Bruker.objects.create_user("emma@eksempel.no", "hemmelig1")


@pytest.fixture
def jonas():
    return Bruker.objects.create_user("jonas@eksempel.no", "hemmelig1")


MODELLER = (CV, Analyse, Brev, CVForbedring)


def lag_alt(bruker, tekst: str = "CV") -> dict:
    """Lager hele kjeden og gir `pk` for hver rad, med modellen som nøkkel."""
    cv = CV.objects.create(bruker=bruker, filnavn="cv.txt", fil=b"CV", tekst=tekst)
    analyse = Analyse.objects.create(cv=cv)
    brev = Brev.objects.create(analyse=analyse)
    forbedring = CVForbedring.objects.create(analyse=analyse)
    return {CV: cv.pk, Analyse: analyse.pk, Brev: brev.pk, CVForbedring: forbedring.pk}


def ingenting_igjen(pker: dict) -> bool:
    return not any(modell.objects.filter(pk=pk).exists() for modell, pk in pker.items())


def finnes_alt(pker: dict) -> bool:
    return all(modell.objects.filter(pk=pk).exists() for modell, pk in pker.items())


def test_slett_cv_sletter_analyse_brev_og_cv_forbedring(emma):
    pker = lag_alt(emma)
    slett_cv(emma)
    assert ingenting_igjen(pker)
    assert Bruker.objects.filter(pk=emma.pk).exists()
    assert siste_steg(emma) == 1


def test_slettingen_gjennom_siden_sletter_alt_og_beholder_kontoen(client, emma):
    pker = lag_alt(emma)
    client.force_login(emma)

    respons = client.post(URL)
    assert respons.status_code == 302
    assert respons["Location"] == reverse("dokumenter:cv")
    assert ingenting_igjen(pker)
    assert Bruker.objects.filter(pk=emma.pk).exists()
    assert client.session.get("_auth_user_id") == str(emma.pk)

    html = client.get(respons["Location"]).content.decode()
    assert "<h1>Hvilken CV vil du bruke?</h1>" in html
    assert meldinger.DOKUMENTER_SLETTET in html
    # Varselet om at analysen erstattes, hører ikke hjemme uten analyse.
    assert meldinger.ANALYSEN_ERSTATTES not in html


def test_to_brukere_jonas_beholder_cv_en_og_analysen(client, emma, jonas):
    emmas = lag_alt(emma)
    jonas_pker = lag_alt(jonas)
    client.force_login(emma)

    client.post(URL)

    assert ingenting_igjen(emmas)
    assert finnes_alt(jonas_pker)
    for modell in MODELLER:
        assert modell.objects.count() == 1
    assert siste_steg(jonas) == 4


@pytest.mark.django_db(transaction=True)
def test_cv_en_finnes_ikke_som_bytes_i_databasen_etterpa(client, tmp_path):
    # SM-9, AD-19: `secure_delete` overskriver de slettede radene i selve
    # databasefila (se testen av Slett konto i tests/test_slett_konto_data.py).
    kari = Bruker.objects.create_user("kari.slett.dokumenter@eksempel.no", "hemmelig1")
    cv_tekst = "Kari Nordmann, sykepleier i Ålesund"
    lag_alt(kari, tekst=cv_tekst)
    with connection.cursor() as cursor:
        cursor.execute("SELECT filnavn, fil, tekst FROM dokumenter_cv")
        tokens = [kolonne.encode("ascii") for kolonne in cursor.fetchone()]

    for_slettingen = databasen_som_bytes(tmp_path, "for.sqlite3")
    for token in tokens:
        assert token in for_slettingen

    client.force_login(kari)
    assert client.post(URL).status_code == 302

    etter = databasen_som_bytes(tmp_path, "etter.sqlite3")
    assert CV._meta.db_table.encode("ascii") in etter  # Tabellen er med
    for token in tokens:
        assert token not in etter
    assert cv_tekst.encode("utf-8") not in etter
    # Kontoen beholdes.
    assert Bruker.objects.filter(pk=kari.pk).exists()

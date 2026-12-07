"""FR-17, NFR-2, AD-8, AD-9, AD-11, AD-19: Slett konto tar med seg alle dataene.

Radene i matrisen i spec-en for story 1.4 som trenger `CV` og `Analyse`, og
som derfor står her og ikke i `kontoer/tests/` (AD-2): CASCADE fra `Bruker`
til `CV` → `Analyse` → `Brev`/`CVForbedring`, sletting av en CV som ikke
kan dekrypteres (AD-9), og at e-posten og CV-teksten ikke finnes som bytes i
en kopi av databasen etterpå (`secure_delete`, AD-19). `secure_delete`
overskriver de slettede radene i selve databasefila, ikke i kopier som
tilbakerullingsjournalen eller sikkerhetskopier. Resten av slettingen
testes i `kontoer/tests/test_slett_konto.py`.
"""

import sqlite3

import pytest
from cryptography.fernet import Fernet
from django.db import connection
from django.db.models import signals
from django.test import Client, override_settings
from django.urls import reverse

from analyse.models import Analyse, Brev, CVForbedring
from dokumenter.models import CV
from kjerne.feil import Dekrypteringsfeil
from kontoer.models import Bruker

EMAIL = "kari.nordmann.slett@eksempel.no"
PASSORD = "hemmelig1"
CV_TEKST = "Kari Nordmann\nSykepleier i Ålesund\nTelefon 987 65 432"
FIL = b"%PDF-1.4 Kari Nordmann sykepleier"


def lag_alt(bruker) -> CV:
    cv = CV.objects.create(bruker=bruker, filnavn="kari_cv.pdf", fil=FIL, tekst=CV_TEKST)
    analyse = Analyse.objects.create(cv=cv)
    Brev.objects.create(analyse=analyse)
    CVForbedring.objects.create(analyse=analyse)
    return cv


def slett(bruker) -> Client:
    nettleser = Client()
    nettleser.force_login(bruker)
    respons = nettleser.post(reverse("kontoer:slett_konto"))
    assert respons.status_code == 302
    assert respons["Location"] == reverse("kontoer:logg_inn")
    return nettleser


def databasen_som_bytes(tmp_path, navn: str) -> bytes:
    """Kopierer testdatabasen i minnet til en fil og leser bytene direkte."""
    connection.ensure_connection()
    sti = tmp_path / navn
    kopi = sqlite3.connect(sti)
    try:
        connection.connection.backup(kopi)
    finally:
        kopi.close()
    return sti.read_bytes()


def test_ingen_slettemottakere_pa_cv_eller_analyse():
    # Uten mottakere henter Django bare nøklene, og de krypterte feltene
    # leses aldri (AD-9).
    for modell in (CV, Analyse, Brev, CVForbedring):
        assert not signals.pre_delete.has_listeners(modell)
        assert not signals.post_delete.has_listeners(modell)


@pytest.mark.django_db
def test_cascade_sletter_cv_analyse_brev_og_cv_forbedring():
    kari = Bruker.objects.create_user(EMAIL, password=PASSORD)
    lag_alt(kari)
    ola = Bruker.objects.create_user("ola@eksempel.no", password=PASSORD)
    olas_cv = lag_alt(ola)

    slett(kari)

    assert not Bruker.objects.filter(pk=kari.pk).exists()
    assert list(CV.objects.values_list("pk", flat=True)) == [olas_cv.pk]
    assert list(Analyse.objects.values_list("cv_id", flat=True)) == [olas_cv.pk]
    assert Brev.objects.count() == 1
    assert CVForbedring.objects.count() == 1
    # Den andre brukerens CV kan fortsatt leses.
    assert CV.objects.get(bruker=ola).tekst == CV_TEKST


@pytest.mark.django_db
def test_cv_som_ikke_kan_dekrypteres_slettes_likevel():
    kari = Bruker.objects.create_user(EMAIL, password=PASSORD)
    with override_settings(KRYPTERINGSNOKKEL=Fernet.generate_key().decode("ascii")):
        lag_alt(kari)
    with pytest.raises(Dekrypteringsfeil):
        CV.objects.get(bruker=kari)

    slett(kari)

    assert not Bruker.objects.exists()
    assert not CV.objects.exists()
    assert not Analyse.objects.exists()
    assert not Brev.objects.exists()
    assert not CVForbedring.objects.exists()


@pytest.mark.django_db(transaction=True)
def test_eposten_og_cv_en_finnes_ikke_som_bytes_i_databasen_etterpa(tmp_path):
    kari = Bruker.objects.create_user(EMAIL, password=PASSORD)
    lag_alt(kari)
    with connection.cursor() as cursor:
        cursor.execute("SELECT filnavn, fil, tekst FROM dokumenter_cv")
        tokens = [kolonne.encode("ascii") for kolonne in cursor.fetchone()]

    # Kontroll: før slettingen finnes e-posten og de krypterte kolonnene i kopien.
    for_slettingen = databasen_som_bytes(tmp_path, "for.sqlite3")
    assert EMAIL.encode("utf-8") in for_slettingen
    for token in tokens:
        assert token in for_slettingen

    slett(kari)

    etter = databasen_som_bytes(tmp_path, "etter.sqlite3")
    assert Bruker._meta.db_table.encode("ascii") in etter  # Tabellen er med
    assert EMAIL.encode("utf-8") not in etter
    for token in tokens:
        assert token not in etter
    assert CV_TEKST.encode("utf-8") not in etter
    assert "Sykepleier i Ålesund".encode("utf-8") not in etter

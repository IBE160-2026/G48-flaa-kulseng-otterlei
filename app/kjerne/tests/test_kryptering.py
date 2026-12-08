"""FR-15, NFR-3, AD-9: kryptering med Fernet og de krypterte felttypene.

Feltene testes på en modell som bare finnes i testen. Den lages med
`isolate_apps` og `connection.schema_editor()`, så det ikke blir en migrering
for den. SQLite kan ikke endre tabeller inne i en transaksjon, så testene med
modellen bruker `transactional_db`.
"""

import json
import sqlite3

import pytest
from cryptography.fernet import Fernet
from django.db import connection, models
from django.test import override_settings
from django.test.utils import isolate_apps

from kjerne.feil import Dekrypteringsfeil
from kjerne.felt import KryptertBinaerFelt, KryptertJSONFelt, KryptertTekstFelt
from kjerne.kryptering import dekrypter, krypter

KJENT_TEKST = "Kari Nordmann kan Python og SQL – søker jobb i Ålesund"
KJENT_JSON = {"krav": [{"krav": "Førerkort klasse B", "status": "mangler"}], "andel": 0.5}
KJENT_BYTES = b"%PDF-1.7 hemmelig CV-innhold 0123456789"


def ny_nokkel() -> str:
    return Fernet.generate_key().decode("ascii")


# Kryptering uten database


def test_krypter_og_dekrypter_gir_samme_bytes():
    token = krypter(KJENT_TEKST.encode("utf-8"))
    assert isinstance(token, str)
    assert KJENT_TEKST not in token
    assert dekrypter(token) == KJENT_TEKST.encode("utf-8")


def test_samme_verdi_gir_nytt_token_hver_gang():
    assert krypter(b"abc") != krypter(b"abc")


def test_feil_nokkel_gir_dekrypteringsfeil():
    token = krypter(b"abc")
    with override_settings(KRYPTERINGSNOKKEL=ny_nokkel()):
        with pytest.raises(Dekrypteringsfeil):
            dekrypter(token)


@pytest.mark.parametrize("token", ["tull", "", "gAAAAA", "ø-ikke-ascii"])
def test_ugyldig_token_gir_dekrypteringsfeil(token):
    with pytest.raises(Dekrypteringsfeil):
        dekrypter(token)


def test_nokkelen_leses_ved_hvert_kall():
    nokkel = ny_nokkel()
    with override_settings(KRYPTERINGSNOKKEL=nokkel):
        token = krypter(b"abc")
    assert Fernet(nokkel.encode("ascii")).decrypt(token.encode("ascii")) == b"abc"


@pytest.mark.parametrize(
    "verdi",
    [(1, 2), {1: "tall som nøkkel"}, float("nan"), {"a"}, object(), b"bytes"],
)
def test_json_feltet_tar_bare_imot_gyldig_json(verdi):
    with pytest.raises((TypeError, ValueError)):
        KryptertJSONFelt().get_prep_value(verdi)


def test_tekstfeltet_tar_bare_imot_tekst():
    with pytest.raises(TypeError):
        KryptertTekstFelt().get_prep_value(b"bytes")


def test_binaerfeltet_tar_bare_imot_bytes():
    with pytest.raises(TypeError):
        KryptertBinaerFelt().get_prep_value("tekst")


def test_none_krypteres_ikke():
    for felt in (KryptertTekstFelt(), KryptertJSONFelt(), KryptertBinaerFelt()):
        assert felt.get_prep_value(None) is None
        assert felt.from_db_value(None, None, connection) is None


# Feltene på en testmodell i databasen


@pytest.fixture
def Dokument(transactional_db):
    with isolate_apps("kjerne"):

        class Dokument(models.Model):
            tekst = KryptertTekstFelt(null=True)
            data = KryptertJSONFelt(null=True)
            fil = KryptertBinaerFelt(null=True)

            class Meta:
                app_label = "kjerne"

    with connection.schema_editor() as editor:
        editor.create_model(Dokument)
    yield Dokument
    with connection.schema_editor() as editor:
        editor.delete_model(Dokument)


def test_verdiene_leses_tilbake_likt(Dokument):
    dokument = Dokument.objects.create(tekst=KJENT_TEKST, data=KJENT_JSON, fil=KJENT_BYTES)
    lest = Dokument.objects.get(pk=dokument.pk)
    assert lest.tekst == KJENT_TEKST
    assert lest.data == KJENT_JSON
    assert lest.fil == KJENT_BYTES
    assert isinstance(lest.fil, bytes)


def test_none_forblir_none(Dokument):
    dokument = Dokument.objects.create()
    lest = Dokument.objects.get(pk=dokument.pk)
    assert (lest.tekst, lest.data, lest.fil) == (None, None, None)


def test_json_verdier_som_ikke_er_ordboker(Dokument):
    for verdi in (["a", "b"], "tekst", 3, 0.5, True, []):
        dokument = Dokument.objects.create(data=verdi)
        assert Dokument.objects.get(pk=dokument.pk).data == verdi


def test_kolonnene_inneholder_fernet_tokens(Dokument):
    dokument = Dokument.objects.create(tekst=KJENT_TEKST, data=KJENT_JSON, fil=KJENT_BYTES)
    with connection.cursor() as cursor:
        cursor.execute(
            f"SELECT tekst, data, fil FROM {Dokument._meta.db_table} WHERE id = %s",
            [dokument.pk],
        )
        rad = cursor.fetchone()
    for kolonne in rad:
        assert kolonne.startswith("gAAAAA")  # Fernet versjon 0x80
    assert dekrypter(rad[1]) == json.dumps(KJENT_JSON, ensure_ascii=False).encode("utf-8")


def test_ingen_klartekst_i_databasefila(Dokument, tmp_path):
    # FR-15: kopierer databasen i minnet til en fil og leser bytene direkte.
    Dokument.objects.create(tekst=KJENT_TEKST, data=KJENT_JSON, fil=KJENT_BYTES)
    connection.ensure_connection()
    kopi_sti = tmp_path / "kopi.sqlite3"
    kopi = sqlite3.connect(kopi_sti)
    try:
        connection.connection.backup(kopi)
    finally:
        kopi.close()
    innhold = kopi_sti.read_bytes()

    assert Dokument._meta.db_table.encode("ascii") in innhold  # Tabellen er med
    assert b"gAAAAA" in innhold
    assert KJENT_TEKST.encode("utf-8") not in innhold
    assert "Ålesund".encode("utf-8") not in innhold
    assert "Førerkort klasse B".encode("utf-8") not in innhold
    assert b"hemmelig CV-innhold" not in innhold


def test_verdi_lagret_med_en_annen_nokkel_gir_dekrypteringsfeil(Dokument):
    with override_settings(KRYPTERINGSNOKKEL=ny_nokkel()):
        dokument = Dokument.objects.create(tekst=KJENT_TEKST)
    with pytest.raises(Dekrypteringsfeil):
        Dokument.objects.get(pk=dokument.pk)


def test_feltene_lages_i_migreringer_med_riktig_sti():
    for felt in (KryptertTekstFelt(), KryptertJSONFelt(), KryptertBinaerFelt()):
        navn, sti, args, kwargs = felt.deconstruct()
        assert sti == f"kjerne.felt.{type(felt).__name__}"
        assert kwargs == {}
    assert KryptertBinaerFelt(editable=True).deconstruct()[3] == {"editable": True}

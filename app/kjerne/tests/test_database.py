"""AD-19, FR-17: SQLite overskriver slettede rader (secure_delete)."""

import pytest
from django.db import connection


@pytest.mark.django_db
def test_secure_delete_er_pa():
    with connection.cursor() as cursor:
        cursor.execute("PRAGMA secure_delete")
        assert cursor.fetchone()[0] == 1


def test_transaksjoner_tar_skrivelasen_med_en_gang():
    # Hindrer «database is locked» ved to samtidige skrivinger (Ole i #104).
    from django.conf import settings

    assert settings.DATABASES["default"]["OPTIONS"]["transaction_mode"] == "IMMEDIATE"

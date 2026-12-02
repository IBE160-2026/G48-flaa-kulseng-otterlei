"""AD-19, FR-17: SQLite overskriver slettede rader (secure_delete)."""

import pytest
from django.db import connection


@pytest.mark.django_db
def test_secure_delete_er_pa():
    with connection.cursor() as cursor:
        cursor.execute("PRAGMA secure_delete")
        assert cursor.fetchone()[0] == 1

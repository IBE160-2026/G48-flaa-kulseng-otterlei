"""Databaseoppsett for SQLite (AD-19, FR-17).

`PRAGMA secure_delete = ON` settes hver gang appen kobler til databasen, så
slettede rader overskrives og ikke kan leses i databasefila etterpå.
"""


def sett_secure_delete(sender, connection, **kwargs) -> None:
    """Mottaker for signalet connection_created (koblet til i KjerneConfig)."""
    if connection.vendor == "sqlite":
        with connection.cursor() as cursor:
            cursor.execute("PRAGMA secure_delete = ON")

"""Django-appen kjerne (AD-19): kobler databaseoppsettet til ved oppstart."""

from django.apps import AppConfig
from django.db.backends.signals import connection_created


class KjerneConfig(AppConfig):
    name = "kjerne"
    verbose_name = "Kjerne"

    def ready(self) -> None:
        from kjerne.database import sett_secure_delete

        connection_created.connect(
            sett_secure_delete, dispatch_uid="kjerne.sett_secure_delete"
        )

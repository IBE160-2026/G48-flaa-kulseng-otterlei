"""Django-appen eksport (AD-2): brevet i steg 4 som fil (Epic 7).

`eksport` avhenger av `analyse`, aldri omvendt (AD-2).
"""

from django.apps import AppConfig


class EksportConfig(AppConfig):
    name = "eksport"
    verbose_name = "Eksport"

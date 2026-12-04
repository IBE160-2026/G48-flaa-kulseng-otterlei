"""Django-appen ki (AD-2, AD-3).

`ki` er en Django-app bare fordi den skal ha management-kommandoen
`lag_lagrede_svar` (AD-6). Den har ingen modeller.
"""

from django.apps import AppConfig


class KiConfig(AppConfig):
    name = "ki"
    verbose_name = "KI"

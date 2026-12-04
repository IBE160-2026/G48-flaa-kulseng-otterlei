"""Valgene for innstillingene som Django TextChoices (AD-16).

Verdiene er de samme som i `ki.modeller.Innstillinger` (AD-3). En test i
`ki/tests/test_modeller.py` sjekker det. Etikettene er teksten brukeren ser.
"""

from django.db import models


class Sprak(models.TextChoices):
    NORSK = "nb", "Norsk"
    ENGELSK = "en", "Engelsk"


class Tone(models.TextChoices):
    FORMELL = "formell", "Formell"
    UFORMELL = "uformell", "Uformell"


class Svarform(models.TextChoices):
    FULLT_UTKAST = "fullt_utkast", "Fullt utkast"
    KUN_FORSLAG = "kun_forslag", "Kun forslag"

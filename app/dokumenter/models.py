"""CV-en til en bruker (FR-1, FR-2, FR-15, FR-16, AD-8, AD-21).

Første ledd i kjeden `Bruker` → `CV` → `Analyse` → `Brev` og `CVForbedring`.
Hvert ledd er `OneToOne` med `CASCADE`, så sletting av CV-en sletter resten.
Story 0.4 lager bare koblingen. Story 2.1 legger til feltene med egen
migrering, og alt dokumentinnhold skal i de krypterte feltene i
`kjerne/felt.py` (AD-9). Bare `dokumenter` skriver til modellen (AD-2).
"""

from django.conf import settings
from django.db import models


class CV(models.Model):
    bruker = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cv"
    )

    class Meta:
        verbose_name = "CV"
        verbose_name_plural = "CV-er"

    def __str__(self) -> str:
        return f"CV {self.pk}"

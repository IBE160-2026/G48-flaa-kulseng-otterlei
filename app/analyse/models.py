"""Analysen og det som bygger på den (FR-3 – FR-8, FR-11, FR-18, FR-21, AD-8, AD-21).

Kjeden er `CV` → `Analyse` → `Brev` og `CVForbedring`. Hvert ledd er
`OneToOne` med `CASCADE`, så en ny analyse eller en slettet CV sletter
resten (AD-8). Story 0.4 lager bare koblingene. Hver story legger til sine
felt med egen migrering (story 3.1, 4.x, 5.x og 6.x), og alt dokumentinnhold
skal i de krypterte feltene i `kjerne/felt.py` (AD-9). Bare `analyse`
skriver til modellene (AD-2).
"""

from django.db import models


class Analyse(models.Model):
    cv = models.OneToOneField(
        "dokumenter.CV", on_delete=models.CASCADE, related_name="analyse"
    )

    class Meta:
        verbose_name = "analyse"
        verbose_name_plural = "analyser"

    def __str__(self) -> str:
        return f"Analyse {self.pk}"


class Brev(models.Model):
    analyse = models.OneToOneField(
        Analyse, on_delete=models.CASCADE, related_name="brev"
    )

    class Meta:
        verbose_name = "brev"
        verbose_name_plural = "brev"

    def __str__(self) -> str:
        return f"Brev {self.pk}"


class CVForbedring(models.Model):
    analyse = models.OneToOneField(
        Analyse, on_delete=models.CASCADE, related_name="cv_forbedring"
    )

    class Meta:
        verbose_name = "CV-forbedring"
        verbose_name_plural = "CV-forbedringer"

    def __str__(self) -> str:
        return f"CV-forbedring {self.pk}"

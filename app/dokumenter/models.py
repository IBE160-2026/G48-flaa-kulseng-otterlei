"""CV-en til en bruker (FR-1, FR-2, FR-15, FR-16, AD-8, AD-21).

Første ledd i kjeden `Bruker` → `CV` → `Analyse` → `Brev` og `CVForbedring`.
Hvert ledd er `OneToOne` med `CASCADE`, så sletting av CV-en sletter resten.
Story 0.4 laget koblingen. Story 2.1 la til filnavnet, fila og teksten med
egen migrering (0002). Alt dokumentinnhold ligger i de krypterte feltene i
`kjerne/felt.py` (AD-9). Bare `dokumenter` skriver til modellen (AD-2).

- `filnavn`: navnet på den opplastede fila, for eksempel «cv.pdf».
- `fil`: innholdet i fila, slik den ble lastet opp.
- `tekst`: CV-teksten fra `dokumenter.pdf_innlesing.les_cv`, eller teksten
  brukeren har rettet (FR-2).
"""

from django.conf import settings
from django.db import models

from kjerne.felt import KryptertBinaerFelt, KryptertTekstFelt


class CV(models.Model):
    bruker = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cv"
    )
    filnavn = KryptertTekstFelt()
    fil = KryptertBinaerFelt()
    tekst = KryptertTekstFelt()

    class Meta:
        verbose_name = "CV"
        verbose_name_plural = "CV-er"

    def __str__(self) -> str:
        return f"CV {self.pk}"

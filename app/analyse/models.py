"""Analysen og det som bygger på den (FR-3 – FR-8, FR-11, FR-18, FR-21, AD-8, AD-21).

Kjeden er `CV` → `Analyse` → `Brev` og `CVForbedring`. Hvert ledd er
`OneToOne` med `CASCADE`, så en ny analyse eller en slettet CV sletter
resten (AD-8). Story 0.4 lager bare koblingene. Hver story legger til sine
felt med egen migrering (story 3.1, 4.x, 5.x og 6.x), og alt dokumentinnhold
skal i de krypterte feltene i `kjerne/felt.py` (AD-9). Bare `analyse`
skriver til modellene (AD-2).

Story 5.3 (migrering 0002) la til:

- `Analyse.sprak`: språket for analysen og brevet, som gir `lang` i steg 3
  og 4. Story 3.3 setter det når analysen lages.
- `Brev.svarform` og `Brev.tone`: valgene brukeren gjorde. Alt som viser
  brevet, leser `svarform` (AD-8).
- `Brev.avsnitt` (fullt utkast) og `Brev.punkter` (kun forslag): lister av
  tekst i krypterte felt (AD-9). Det er meningen at akkurat én av dem har
  innhold, ut fra `svarform`. Det sjekker `ki.modeller.Brev` (story 5.1,
  issue #108) når KI-svaret valideres. Django-modellen sjekker det ikke selv,
  og visningen følger alltid `svarform`. At feltene passer med
  `ki.modeller.Brev`, testes i `analyse/tests/test_brev_felt.py`.

Story 3.3 (migrering 0003) la til på `Analyse`:

- `annonse`: stillingsannonsen slik skjemaet i steg 2 renser den (kryptert
  tekst, AD-9).
- `onskede_nokkelord`: lista med ønskede nøkkelord fra skjemaet (kryptert
  JSON).
- `nokkelordresultat`: `Nokkelordresultat.model_dump(mode="json")` fra
  `nokkelord.match` (kryptert JSON). Leses med `model_validate()` i
  `analyse.tjenester` (AD-9). Standardverdien er et tomt resultat, så rader
  fra før og tester som lager `Analyse(cv=cv)`, kan leses.

Story 4.2 (migrering 0004) la til på `Analyse`:

- `gap_analyse`: `ki.modeller.GapAnalyse.model_dump(mode="json")` fra
  `gap_analyse` i KI-laget (kryptert JSON, AD-9). `None` når KI ikke ga noe
  svar (egen CV i testmodus) og i rader fra før.
- `ki_status`: `ok` (standard) eller `ikke_i_testmodus` (story 4.3, AD-8).
  Story 4.6 legger til `forklaring_feilet`.

Story 4.6 (migrering 0006) la til på `Analyse`:

- `forklaring`: `ki.modeller.Forklaring.model_dump(mode="json")` fra
  `nokkelord_forklaring` i KI-laget (kryptert JSON, AD-9). `None` når
  forklaringen ikke ble kjørt (egen CV i testmodus, ingen nøkkelord i
  annonsen), når den feilet, og i rader fra før.
- `ki_status="forklaring_feilet"`: gap-analysen lyktes, men forklaringen
  feilet (AD-8). Steg 3 viser da «Prøv forklaringen igjen», og
  `lag_forklaring` setter `ok` når den lykkes.

Story 6.2 (migrering 0005) la til på `CVForbedring`:

- `forslag`: lista med CV-forslag, hvert som
  `ki.modeller.CVForslag.model_dump(mode="json")` med `del_av_cv` og
  `forslag` (kryptert JSON, AD-9). Leses med `CVForslag.model_validate()` i
  `analyse.tjenester`. Bare `lag_cv_forbedring` skriver feltet, og et nytt
  kall overskriver bare denne raden (AD-8).
"""

from django.db import models

from kjerne.felt import KryptertJSONFelt, KryptertTekstFelt
from kjerne.valg import Sprak, Svarform, Tone


class KIStatus(models.TextChoices):
    """Hvordan KI-delen av analysen gikk (AD-8, story 4.2, 4.3 og 4.6)."""

    OK = "ok", "OK"
    IKKE_I_TESTMODUS = "ikke_i_testmodus", "Ikke i testmodus"
    FORKLARING_FEILET = "forklaring_feilet", "Forklaringen feilet"


def tomt_nokkelordresultat() -> dict:
    """Standardverdien for `Analyse.nokkelordresultat`: ingen nøkkelord (story 3.3)."""
    return {"funnet": [], "mangler": [], "andel": 0.0}


class Analyse(models.Model):
    cv = models.OneToOneField(
        "dokumenter.CV", on_delete=models.CASCADE, related_name="analyse"
    )
    sprak = models.CharField(max_length=2, choices=Sprak.choices, default=Sprak.NORSK)
    annonse = KryptertTekstFelt(default="")
    onskede_nokkelord = KryptertJSONFelt(default=list)
    nokkelordresultat = KryptertJSONFelt(default=tomt_nokkelordresultat)
    gap_analyse = KryptertJSONFelt(null=True, blank=True, default=None)
    ki_status = models.CharField(max_length=20, choices=KIStatus.choices, default=KIStatus.OK)
    forklaring = KryptertJSONFelt(null=True, blank=True, default=None)

    class Meta:
        verbose_name = "analyse"
        verbose_name_plural = "analyser"

    def __str__(self) -> str:
        return f"Analyse {self.pk}"


class Brev(models.Model):
    analyse = models.OneToOneField(
        Analyse, on_delete=models.CASCADE, related_name="brev"
    )
    svarform = models.CharField(
        max_length=12, choices=Svarform.choices, default=Svarform.FULLT_UTKAST
    )
    tone = models.CharField(max_length=8, choices=Tone.choices, default=Tone.FORMELL)
    avsnitt = KryptertJSONFelt(default=list)
    punkter = KryptertJSONFelt(default=list)

    class Meta:
        verbose_name = "brev"
        verbose_name_plural = "brev"

    def __str__(self) -> str:
        return f"Brev {self.pk}"


class CVForbedring(models.Model):
    analyse = models.OneToOneField(
        Analyse, on_delete=models.CASCADE, related_name="cv_forbedring"
    )
    forslag = KryptertJSONFelt(default=list)

    class Meta:
        verbose_name = "CV-forbedring"
        verbose_name_plural = "CV-forbedringer"

    def __str__(self) -> str:
        return f"CV-forbedring {self.pk}"

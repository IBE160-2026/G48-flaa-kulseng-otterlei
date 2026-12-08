"""Grensesnittet til KI-laget og feilene det kan kaste (FR-5 – FR-11, FR-18, FR-21, NFR-5, AD-3).

`KIKlient` har nøyaktig fire operasjoner. Testmodus og Claude får hver sin
implementasjon (`TestmodusKlient` i `ki/testmodus_klient.py` og `ClaudeKlient` i `ki/claude_klient.py`),
og testene bruker `FalskKlient` fra `app/conftest.py` (AD-17). Inn og ut går
bare tekst og pydantic-modeller (AD-2).

Alle feil fra KI-laget er underklasser av `KIFeil`. Tjenestene oversetter dem
til `kjerne.feil.BrukerFeil` med en tekst fra `kjerne/meldinger.py` (AD-20).
"""

from typing import Protocol, runtime_checkable

from ki.modeller import (
    Brev,
    CVForbedringer,
    Forklaring,
    GapAnalyse,
    Innstillinger,
    SprakKode,
)
from nokkelord.modeller import Nokkelordresultat


@runtime_checkable
class KIKlient(Protocol):
    def gap_analyse(self, cv_tekst: str, annonse: str, sprak: SprakKode) -> GapAnalyse:
        """FR-5: sammenligner kravene i annonsen med CV-en."""
        ...

    def brev(
        self, cv_tekst: str, annonse: str, innstillinger: Innstillinger, mangler: list[str]
    ) -> Brev:
        """FR-6 – FR-8: lager søknadsbrevet."""
        ...

    def cv_forbedring(
        self, cv_tekst: str, annonse: str, sprak: SprakKode, mangler: list[str]
    ) -> CVForbedringer:
        """FR-18: foreslår forbedringer av CV-en."""
        ...

    def nokkelord_forklaring(
        self, cv_tekst: str, annonse: str, sprak: SprakKode, resultat: Nokkelordresultat
    ) -> Forklaring:
        """FR-21: forklarer nøkkelordresultatet."""
        ...


class KIFeil(Exception):
    """Felles overklasse for alle feil fra KI-laget (AD-3)."""


class KITidsavbrudd(KIFeil):
    """Claude svarte ikke innen 60 sekunder (AD-4)."""


class KIForbruksgrense(KIFeil):
    """Forbruksgrensen i Claude Console er nådd (AD-4, NFR-9)."""


class KIUgyldigNokkel(KIFeil):
    """API-nøkkelen ble avvist (HTTP 401, AD-4)."""


class KIUtilgjengelig(KIFeil):
    """Andre feil fra Claude API (AD-4)."""


class KIUgyldigSvar(KIFeil):
    """Svaret kunne ikke leses eller ble avbrutt (AD-4, NFR-5)."""


class IkkeITestmodus(KIFeil):
    """Testmodus har ikke lagrede svar for denne CV-en og annonsen (FR-11, AD-6)."""

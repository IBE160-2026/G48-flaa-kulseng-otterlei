"""Felles testfiksturer (NFR-2, AD-3, AD-17).

`falsk_ki` er den eneste lovlige måten å bytte KI-klient på i testene (AD-17).
Den setter `ki._overstyring`, som `ki.hent_klient()` returnerer, og fjerner
den etter testen.

    def test_brev(falsk_ki):
        klient = falsk_ki(svar={"brev": Brev(svarform="fullt_utkast", avsnitt=["Hei"], punkter=[])})
        ...
        assert klient.kall[0][0] == "brev"

    def test_tidsavbrudd(falsk_ki):
        falsk_ki(feil=KITidsavbrudd())

    def test_bare_forklaringen_feiler(falsk_ki):
        falsk_ki(svar={"gap_analyse": gap, "nokkelord_forklaring": KITidsavbrudd()})
"""

from typing import Any

import pytest

import ki
from ki.modeller import Brev, CVForbedringer, Forklaring, GapAnalyse, Innstillinger
from nokkelord.modeller import Nokkelordresultat


class FalskKlient:
    """En `KIKlient` som gir faste svar og husker kallene (AD-17).

    - `svar` er en ordbok fra operasjonsnavn (`gap_analyse`, `brev`,
      `cv_forbedring`, `nokkelord_forklaring`) til det operasjonen skal gi.
      Er svaret et unntak, kastes det, så én operasjon kan feile mens de
      andre lykkes (story 4.6).
    - `feil` er et unntak som kastes ved hvert kall, for eksempel
      `KITidsavbrudd()`.
    - `kall` er en liste med `(operasjon, argumenter)` i den rekkefølgen
      kallene kom.
    """

    def __init__(self, svar: dict[str, Any] | None = None, feil: Exception | None = None) -> None:
        self.svar = dict(svar or {})
        self.feil = feil
        self.kall: list[tuple[str, dict[str, Any]]] = []

    def _svar(self, operasjon: str, argumenter: dict[str, Any]) -> Any:
        self.kall.append((operasjon, argumenter))
        if self.feil is not None:
            raise self.feil
        if operasjon not in self.svar:
            raise AssertionError(f"falsk_ki har ikke fått noe svar for {operasjon}.")
        svar = self.svar[operasjon]
        if isinstance(svar, Exception):
            raise svar
        return svar

    def gap_analyse(self, cv_tekst: str, annonse: str, sprak: str) -> GapAnalyse:
        return self._svar("gap_analyse", {"cv_tekst": cv_tekst, "annonse": annonse, "sprak": sprak})

    def brev(
        self, cv_tekst: str, annonse: str, innstillinger: Innstillinger, mangler: list[str]
    ) -> Brev:
        return self._svar(
            "brev",
            {
                "cv_tekst": cv_tekst,
                "annonse": annonse,
                "innstillinger": innstillinger,
                "mangler": mangler,
            },
        )

    def cv_forbedring(
        self, cv_tekst: str, annonse: str, sprak: str, mangler: list[str]
    ) -> CVForbedringer:
        return self._svar(
            "cv_forbedring",
            {"cv_tekst": cv_tekst, "annonse": annonse, "sprak": sprak, "mangler": mangler},
        )

    def nokkelord_forklaring(
        self, cv_tekst: str, annonse: str, sprak: str, resultat: Nokkelordresultat
    ) -> Forklaring:
        return self._svar(
            "nokkelord_forklaring",
            {"cv_tekst": cv_tekst, "annonse": annonse, "sprak": sprak, "resultat": resultat},
        )


@pytest.fixture
def falsk_ki(monkeypatch):
    """Fabrikk: `falsk_ki(svar=None, feil=None)` gir en `FalskKlient` som
    `ki.hent_klient()` returnerer resten av testen (AD-17)."""

    def lag(svar: dict[str, Any] | None = None, feil: Exception | None = None) -> FalskKlient:
        klient = FalskKlient(svar=svar, feil=feil)
        monkeypatch.setattr(ki, "_overstyring", klient)
        return klient

    return lag

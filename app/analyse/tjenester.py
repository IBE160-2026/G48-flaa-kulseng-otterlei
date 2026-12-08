"""Tjenestene i analyse (FR-13, FR-14, AD-2, AD-8, AD-22).

- `siste_steg(bruker)`: det siste steget i veiviseren brukeren kan nå
  (story 2.2). 1 uten CV, 2 med CV, 3 med `Analyse` og 4 med `Brev`. Dette
  er det eneste stedet steget regnes ut, og det finnes ingen tilstand i
  økten (AD-22). Den spør bare med `exists()` på koblingene, så den leser
  aldri de krypterte feltene.

`analyse` kan lese `dokumenter`, men ikke omvendt (AD-2).
"""

from analyse.models import Analyse, Brev
from dokumenter.models import CV


def siste_steg(bruker) -> int:
    """1 uten CV, 2 med CV, 3 med `Analyse` og 4 med `Brev` (AD-22)."""
    if not CV.objects.filter(bruker=bruker).exists():
        return 1
    if not Analyse.objects.filter(cv__bruker=bruker).exists():
        return 2
    if not Brev.objects.filter(analyse__cv__bruker=bruker).exists():
        return 3
    return 4

"""Tjenestene i analyse (FR-6, FR-7, FR-14, AD-2, AD-8, AD-10, AD-22).

Views i `analyse` kaller bare disse funksjonene (AD-2). Alt hentes med
brukeren fra forespørselen, aldri med en ID fra adressen (AD-10).

- `siste_steg(bruker)`: det siste steget brukeren kan nå, lest av radene i
  databasen: 1 uten CV, 2 med CV, 3 med `Analyse` og 4 med `Brev`. Dette er
  det eneste stedet steget regnes ut (AD-22). Story 2.2 bruker funksjonen
  for `/` og etter innlogging.
- `sti_til_siste_steg(bruker)`: stien til det steget, fra
  `kjerne.fremdrift.STEG`, så stiene ikke skrives på nytt her.
- `hent_brev(bruker)`: brevet til brukeren, eller `None`. Avsnitt og punkter
  som er tomme etter `strip()`, er fjernet (beslutning 3A i spec-en for
  story 5.3, issue #108). Endringen gjelder bare objektet som returneres og
  lagres ikke.
- `brevtekst(brev)`: teksten i tekstfeltet i steg 4 (story 5.5). Fullt utkast
  har én tom linje mellom avsnittene, og kun forslag har ett punkt per linje
  med «– » foran, etter `Brev.svarform` (AD-8). Eksporten i Epic 7 deler
  teksten tilbake på tomme linjer og linjeskift. Derfor blir tomme linjer inne
  i et avsnitt til ett linjeskift, og linjeskift inne i et punkt til mellomrom.
"""

import re

from analyse.models import Analyse, Brev
from dokumenter.models import CV
from kjerne.fremdrift import STEG
from kjerne.valg import Svarform

PUNKTTEGN = "– "
_TOMME_LINJER = re.compile(r"[ \t]*\n\s*\n\s*")
_LINJESKIFT = re.compile(r"\s*\n\s*")


def siste_steg(bruker) -> int:
    """1 uten CV, 2 med CV, 3 med `Analyse` og 4 med `Brev` (AD-22)."""
    if Brev.objects.filter(analyse__cv__bruker=bruker).exists():
        return 4
    if Analyse.objects.filter(cv__bruker=bruker).exists():
        return 3
    if CV.objects.filter(bruker=bruker).exists():
        return 2
    return 1


def sti_til_siste_steg(bruker) -> str:
    """Stien til steget `siste_steg` gir, for eksempel «/cv/»."""
    return STEG[siste_steg(bruker) - 1].sti


def hent_brev(bruker) -> Brev | None:
    """Brevet til brukeren uten tomme avsnitt og punkter, eller `None`."""
    brev = (
        Brev.objects.select_related("analyse")
        .filter(analyse__cv__bruker=bruker)
        .first()
    )
    if brev is None:
        return None
    brev.avsnitt = [avsnitt for avsnitt in brev.avsnitt if avsnitt.strip()]
    brev.punkter = [punkt for punkt in brev.punkter if punkt.strip()]
    return brev


def brevtekst(brev: Brev) -> str:
    """Brevet som én tekst til tekstfeltet i steg 4, ut fra `Brev.svarform` (story 5.5)."""
    if brev.svarform == Svarform.KUN_FORSLAG:
        return "\n".join(
            PUNKTTEGN + _LINJESKIFT.sub(" ", punkt.strip()) for punkt in brev.punkter
        )
    return "\n\n".join(_TOMME_LINJER.sub("\n", avsnitt.strip()) for avsnitt in brev.avsnitt)

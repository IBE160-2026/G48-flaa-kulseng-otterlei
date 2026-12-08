"""Tjenestene i analyse (FR-13, FR-14, AD-2, AD-8, AD-22).

- `siste_steg(bruker)`: det siste steget i veiviseren brukeren kan nå
  (story 2.2). 1 uten CV, 2 med CV, 3 med `Analyse` og 4 med `Brev`. Dette
  er det eneste stedet steget regnes ut, og det finnes ingen tilstand i
  økten (AD-22). Den spør bare med `exists()` på koblingene, så den leser
  aldri de krypterte feltene.
- `eksempelpar_i_testmodus()`: parene eksempelknappene i steg 1 kan bruke
  (story 2.4, FR-9, FR-10). `PAR_I_TESTMODUS` (A, B og C) i testmodus, ellers
  ingen (AD-14). D brukes bare i evalueringen (AD-6).
- `bruk_eksempelpar(bruker, par)`: lagrer CV-fila til paret som brukerens
  CV med `dokumenter.tjenester.lagre_cv` (story 2.4, FR-10). Teksten blir
  da `les_cv()` på parets CV-fil, som er referanseteksten (AD-6). En CV
  brukeren har fra før, erstattes, og analysen slettes med den (AD-8).

`analyse` kan lese `dokumenter`, men ikke omvendt (AD-2). Views importerer
aldri `ki`, så eksempelparene hentes her (AD-2).
"""

from analyse.models import Analyse, Brev
from dokumenter.models import CV
from dokumenter.tjenester import lagre_cv
from ki.eksempelpar import PAR_I_TESTMODUS, hent_eksempelpar
from kjerne.testmodus import er_testmodus


def siste_steg(bruker) -> int:
    """1 uten CV, 2 med CV, 3 med `Analyse` og 4 med `Brev` (AD-22)."""
    if not CV.objects.filter(bruker=bruker).exists():
        return 1
    if not Analyse.objects.filter(cv__bruker=bruker).exists():
        return 2
    if not Brev.objects.filter(analyse__cv__bruker=bruker).exists():
        return 3
    return 4


def eksempelpar_i_testmodus() -> tuple[str, ...]:
    """A, B og C i testmodus, ellers ingen (FR-10, AD-14)."""
    return PAR_I_TESTMODUS if er_testmodus() else ()


def bruk_eksempelpar(bruker, par: str) -> CV:
    """Lagrer CV-en til eksempelparet som brukerens CV (FR-10, AD-6, AD-8).

    Bare parene fra `eksempelpar_i_testmodus()` kan brukes. Andre gir
    `ValueError`, og ingenting lagres. Viewet sjekker det først og gir 404.
    """
    if par not in eksempelpar_i_testmodus():
        raise ValueError(f"Eksempelparet kan ikke brukes her: {par!r}")
    cv_fil = hent_eksempelpar(par).cv_fil
    return lagre_cv(bruker, cv_fil.name, cv_fil.read_bytes())

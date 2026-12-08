"""Oppdelingen av brevteksten før eksport (FR-23, AD-8, story 7.2 og 7.3).

Markdown (7.2) og PDF (7.3) bruker de samme funksjonene, så teksten deles
likt i begge formatene.

- `normaliser_linjeskift(tekst)`: `\\r\\n` og `\\r` blir `\\n`. Nettlesere
  sender linjeskift i et tekstfelt som `\\r\\n`, mens `maxlength` teller `\\n`
  som ett tegn (utsatt fra story 5.5).
- `del_opp(tekst, svarform)`: avsnittene ved fullt utkast eller punktene ved
  kun forslag, etter `Brev.svarform` (AD-8). Formatet er det
  `analyse.tjenester.brevtekst` lager: avsnitt skilt med tomme linjer, og ett
  punkt per linje med «– » foran. Også «- », «— », «• » og «* » fjernes
  først i et punkt. Tomme deler tas bort.
"""

import re

from kjerne.valg import Svarform

_TOMME_LINJER = re.compile(r"\n\s*\n")
# Ett punkttegn først i et punkt: «– » og «- » fra steg 4, og «— », «• » og «* »
# fra innlimt tekst. Et punkt med bare punkttegnet blir tomt.
_PUNKTTEGN = re.compile(r"^[–—•*-](?:\s+|$)")


def normaliser_linjeskift(tekst: str) -> str:
    """Gjør `\\r\\n` og `\\r` om til `\\n`."""
    return tekst.replace("\r\n", "\n").replace("\r", "\n")


def del_opp(tekst: str, svarform: str) -> list[str]:
    """Avsnitt (fullt utkast) eller punkter uten «– » (kun forslag), uten tomme deler."""
    tekst = normaliser_linjeskift(tekst)
    if svarform == Svarform.KUN_FORSLAG:
        deler = (_PUNKTTEGN.sub("", linje.strip()) for linje in tekst.split("\n"))
    else:
        deler = _TOMME_LINJER.split(tekst)
    return [del_.strip() for del_ in deler if del_.strip()]

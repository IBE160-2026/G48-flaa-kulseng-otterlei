"""Normalisering av tekst før sammenligning og hashing (AD-6, AD-8).

`normaliser` ligger i kjerne/, fordi både `dokumenter` og `ki` bruker den, og
`dokumenter` ikke får importere `ki` (AD-2).
"""

import re
import unicodedata

_MELLOMROM_PA_LINJESLUTT = re.compile(r"[^\S\n]+$", flags=re.MULTILINE)
_TRE_ELLER_FLERE_LINJESKIFT = re.compile(r"\n{3,}")


def normaliser(tekst: str) -> str:
    """Gjør teksten lik uansett hvordan den er lagret eller limt inn (AD-6).

    Reglene brukes i denne rekkefølgen:
    1. Unicode NFC
    2. `\r\n` og `\r` blir `\n`
    3. mellomrom på slutten av linjene fjernes
    4. tre eller flere linjeskift blir to
    5. mellomrom først og sist fjernes
    """
    tekst = unicodedata.normalize("NFC", tekst)
    tekst = tekst.replace("\r\n", "\n").replace("\r", "\n")
    tekst = _MELLOMROM_PA_LINJESLUTT.sub("", tekst)
    tekst = _TRE_ELLER_FLERE_LINJESKIFT.sub("\n\n", tekst)
    return tekst.strip()

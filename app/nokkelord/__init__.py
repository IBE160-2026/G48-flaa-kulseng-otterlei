"""Nøkkelordanalysen: ren, deterministisk Python uten Django (FR-19 – FR-21, AD-2, AD-7).

- Story 0.4: typene i `nokkelord/modeller.py`, som `ki/port.py` trenger.
- Story 3.1: `finn_nokkelord` og `match` i `nokkelord/treff.py`, brukt som
  `nokkelord.finn_nokkelord` og `nokkelord.match`.

Pakken importerer aldri Django (AD-2).
"""

from nokkelord.treff import finn_nokkelord, match

__all__ = ["finn_nokkelord", "match"]

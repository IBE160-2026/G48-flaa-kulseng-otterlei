"""Låsen rundt KI-kallene, så et dobbeltklikk ikke gir to kall (AD-12, UX-DR31).

Alle fire KI-operasjonene kjøres inne i `ki_las(bruker_id)`. Det er én lås i
minnet per bruker. Appen kjøres med én prosess (AD-18), så en lås i minnet
holder, og den blir aldri stående etter et krasj.
"""

import threading
from collections.abc import Iterator
from contextlib import contextmanager

from kjerne import meldinger
from kjerne.feil import BrukerFeil

_laser: dict[int, threading.Lock] = {}
_laser_vakt = threading.Lock()


def _las_for(bruker_id: int) -> threading.Lock:
    with _laser_vakt:
        return _laser.setdefault(bruker_id, threading.Lock())


@contextmanager
def ki_las(bruker_id: int) -> Iterator[None]:
    """Kjører blokken bare hvis brukeren ikke har et annet KI-kall som jobber.

    Låsen prøves uten å vente. Er den opptatt, kastes `BrukerFeil` med
    `meldinger.KI_OPPTATT`. Låsen slippes alltid, også ved unntak.
    """
    las = _las_for(bruker_id)
    if not las.acquire(blocking=False):
        raise BrukerFeil(meldinger.KI_OPPTATT)
    try:
        yield
    finally:
        las.release()

"""KI-laget: grensesnittet, typene og eneste vei til en klient (AD-2, AD-3, AD-17).

`hent_klient()` er den eneste måten å få en `KIKlient` på. Tjenestene kaller
den alltid gjennom modulen (`ki.hent_klient()`), aldri med
`from ki import hent_klient`, så testene kan bytte klienten ett sted.

`_overstyring` settes bare av fiksturen `falsk_ki` i `app/conftest.py` (AD-17).
"""

from ki.port import KIKlient, KIUgyldigNokkel
from ki.testmodus_klient import TestmodusKlient
from kjerne import testmodus

_overstyring: KIKlient | None = None


def hent_klient() -> KIKlient:
    """Gir KI-klienten appen skal bruke (FR-9, AD-3, AD-14).

    1. Har testene satt en overstyring, returneres den.
    2. I testmodus returneres `TestmodusKlient`.
    3. Ellers skal `ClaudeKlient` returneres. Den kommer i story 4.4, og til
       da kastes `KIUgyldigNokkel`.
    """
    if _overstyring is not None:
        return _overstyring
    if testmodus.er_testmodus():
        return TestmodusKlient()
    raise KIUgyldigNokkel("ClaudeKlient finnes ikke ennå (story 4.4). Bruk testmodus.")

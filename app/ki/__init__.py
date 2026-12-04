"""KI-laget: grensesnittet, typene og eneste vei til en klient (AD-2, AD-3, AD-17).

`hent_klient()` er den eneste måten å få en `KIKlient` på. Tjenestene kaller
den alltid gjennom modulen (`ki.hent_klient()`), aldri med
`from ki import hent_klient`, så testene kan bytte klienten ett sted.

`_overstyring` settes bare av fiksturen `falsk_ki` i `app/conftest.py` (AD-17).
"""

from ki.port import KIKlient

_overstyring: KIKlient | None = None


def hent_klient() -> KIKlient:
    """Gir KI-klienten appen skal bruke (AD-3).

    Har testene satt en overstyring, returneres den. `TestmodusKlient` og
    `ClaudeKlient` kommer i story 4.1 og 4.4. Til da kaster funksjonen
    `NotImplementedError`, fordi ingen tjeneste kaller KI før Epic 4.
    """
    if _overstyring is not None:
        return _overstyring
    raise NotImplementedError(
        "KI-klientene finnes ikke ennå. TestmodusKlient og ClaudeKlient kommer i "
        "story 4.1 og 4.4. Bruk fiksturen falsk_ki i testene."
    )

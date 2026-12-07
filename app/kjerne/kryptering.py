"""Kryptering av dokumentinnhold med Fernet (FR-15, NFR-3, AD-9).

All kryptering i appen går gjennom `krypter` og `dekrypter`. Nøkkelen leses
fra `settings.KRYPTERINGSNOKKEL` ved hvert kall, ikke én gang ved import, så
testene kan bytte den med `override_settings`. Felttypene i `kjerne/felt.py`
bruker disse funksjonene.
"""

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings

from kjerne.feil import Dekrypteringsfeil


def _fernet() -> Fernet:
    return Fernet(settings.KRYPTERINGSNOKKEL)


def krypter(data: bytes) -> str:
    """Krypterer bytene og gir Fernet-tokenet som ASCII-tekst."""
    return _fernet().encrypt(data).decode("ascii")


def dekrypter(token: str) -> bytes:
    """Dekrypterer et Fernet-token.

    Kaster `Dekrypteringsfeil` hvis tokenet er laget med en annen nøkkel, er
    endret eller ikke er et Fernet-token (AD-9).
    """
    try:
        return _fernet().decrypt(token.encode("ascii"))
    except (InvalidToken, UnicodeEncodeError) as feil:
        raise Dekrypteringsfeil from feil

"""Om appen kjører i testmodus (FR-9, AD-14).

Testmodus er på når TESTMODUS=true eller ANTHROPIC_API_KEY er tom. Verdien
regnes ut én gang i config/settings.py, og denne modulen er det eneste stedet
som leser den. ki.hent_klient(), testmodus-banneret og knappene «Prøv med
eksempel» bruker er_testmodus().
"""

from django.conf import settings


def er_testmodus() -> bool:
    """Sann når appen bruker lagrede KI-svar i stedet for Claude API."""
    return bool(settings.TESTMODUS)

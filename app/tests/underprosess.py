"""Hjelper som kjører Python i en egen prosess med eget miljø (AD-14, AD-17).

Innstillingene leses bare én gang, når Django starter. For å teste hva som
skjer med andre miljøvariabler, startes derfor en ny prosess. Variablene
settes med monkeypatch, så prosessen arver dem og testmiljøet settes tilbake
etterpå. Alle seks variablene i AD-14 settes, så en lokal app/.env ikke
påvirker resultatet (load_dotenv overskriver ikke variabler som finnes).
"""

import subprocess
import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent.parent

STANDARD_MILJO = {
    "DJANGO_SECRET_KEY": "test-hemmelig-nokkel-for-underprosess",
    "DJANGO_DEBUG": "true",
    "KRYPTERINGSNOKKEL": "MDEyMzQ1Njc4OWFiY2RlZjAxMjM0NTY3ODlhYmNkZWY=",
    "ANTHROPIC_API_KEY": "",
    "KI_MODELL": "claude-opus-5-5",
    "TESTMODUS": "false",
}


def kjor_python(monkeypatch, *argumenter: str, **miljo: str) -> subprocess.CompletedProcess:
    """Kjører `python <argumenter>` fra app/ med config.settings og miljøet gitt."""
    for navn, verdi in {**STANDARD_MILJO, **miljo}.items():
        monkeypatch.setenv(navn, verdi)
    monkeypatch.setenv("DJANGO_SETTINGS_MODULE", "config.settings")
    monkeypatch.setenv("PYTHONIOENCODING", "utf-8")
    return subprocess.run(
        [sys.executable, *argumenter],
        cwd=APP_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
    )

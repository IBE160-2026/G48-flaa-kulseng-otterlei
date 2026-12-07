"""Innstillinger for testene (AD-17, NFR-2).

Setter testverdier i miljøet før settings.py lastes, så testene kjører uten
app/.env, uten nettverk og uten API-nøkkel. load_dotenv() overskriver ikke
variabler som finnes fra før, så en lokal .env med ekte nøkkel påvirker ikke
testene. Testmodus er alltid på.
"""

import os
import secrets

from cryptography.fernet import Fernet

os.environ["DJANGO_SECRET_KEY"] = "test-" + secrets.token_urlsafe(32)
os.environ["KRYPTERINGSNOKKEL"] = Fernet.generate_key().decode("ascii")
os.environ["TESTMODUS"] = "true"
os.environ["ANTHROPIC_API_KEY"] = ""
os.environ["KI_MODELL"] = "claude-opus-5-5"
os.environ["DJANGO_DEBUG"] = "true"

from .settings import *  # noqa: E402, F403

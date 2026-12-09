"""Innstillingene til appen (FR-9, FR-13, NFR-1, NFR-3, AD-9, AD-10, AD-11, AD-14, AD-19).

Dette er det eneste stedet som leser miljøvariabler (AD-14). De leses fra
app/.env med python-dotenv. Variabler som allerede finnes i miljøet,
overskrives ikke, så testinnstillingene (settings_test.py) kan sette sine egne
verdier først.
"""

import os
from pathlib import Path

from cryptography.fernet import Fernet
from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

from kjerne.grenser import CV_FIL_MAKS_BYTE, PASSORD_MIN

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


SANNE_VERDIER = {"true", "1", "ja", "yes", "on"}


def _tekst(navn: str, standard: str = "") -> str:
    """Verdien til en variabel. Mangler den eller er tom, brukes standarden."""
    return os.getenv(navn, "").strip() or standard


def _sann(navn: str, standard: str) -> bool:
    return _tekst(navn, standard).lower() in SANNE_VERDIER


def _stopp(navn: str, problem: str) -> ImproperlyConfigured:
    """Feilen som stopper appen, med hjelpen om `python lag_env.py` (AD-14)."""
    return ImproperlyConfigured(
        f"{navn} {problem}. Kjør `python lag_env.py` fra mappen "
        "app/ for å lage .env med nye nøkler. Finnes app/.env allerede, "
        f"legger du inn {navn} der, eller sletter app/.env og "
        "app/db.sqlite3 og kjører `python lag_env.py` igjen. "
        "Se «Kom i gang» i README."
    )


def _pakrevd(navn: str) -> str:
    """Henter en nøkkel appen ikke kan starte uten (AD-14)."""
    verdi = _tekst(navn)
    if not verdi:
        raise _stopp(navn, "mangler i app/.env")
    return verdi


def _fernet_nokkel(navn: str) -> str:
    """Henter krypteringsnøkkelen og sjekker at Fernet godtar den (AD-9, issue #56).

    En avkortet eller ugyldig nøkkel ville ellers latt appen starte og gitt en
    uforståelig feil første gang noe krypteres.
    """
    verdi = _pakrevd(navn)
    try:
        Fernet(verdi)
    except (ValueError, TypeError):
        raise _stopp(navn, "i app/.env er ikke en gyldig Fernet-nøkkel") from None
    return verdi


# Hemmeligheter og modus (AD-14)

SECRET_KEY = _pakrevd("DJANGO_SECRET_KEY")
KRYPTERINGSNOKKEL = _fernet_nokkel("KRYPTERINGSNOKKEL")
ANTHROPIC_API_KEY = _tekst("ANTHROPIC_API_KEY")
KI_MODELL = _tekst("KI_MODELL", "claude-opus-5-5")

# Sann når TESTMODUS er true (eller 1, ja, yes, on) eller API-nøkkelen er tom. Bare
# kjerne.testmodus.er_testmodus() leser verdien (FR-9, AD-14).
TESTMODUS = _sann("TESTMODUS", "false") or not ANTHROPIC_API_KEY

# Eksempelparene med fasit og lagrede KI-svar. Testene kan bytte mappen (AD-6).
EKSEMPLER_DIR = BASE_DIR / "testdata" / "eksempler"

# Evalueringsrapportene fra `lag_lagrede_svar` (AD-6, NFR-11). Testene kan bytte mappen.
EVALUERING_DIR = BASE_DIR.parent / "docs" / "evaluering"

# Appen kjøres bare lokalt, og runserver viser ikke CSS og JavaScript uten
# DEBUG (AD-14, AD-18).
DEBUG = _sann("DJANGO_DEBUG", "true")

ALLOWED_HOSTS = ["localhost", "127.0.0.1"]


# Apper og mellomvare (AD-1, AD-2). Django-admin er ikke med.

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "kjerne",
    "kontoer",
    "dokumenter",
    "analyse",
    "eksport",
    "ki",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    # Rett etter meldingene: melding om utløpt økt (FR-13, UX-DR34)
    "kjerne.mellomvare.UtloptOktMellomvare",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    # Sist, så den får Dekrypteringsfeil først (AD-9)
    "kjerne.mellomvare.DekrypteringsfeilMellomvare",
]

# Norsk side i stedet for Djangos engelske 403-side når CSRF-nøkkelen er
# utdatert, for eksempel etter innlogging i en annen fane (issue #106).
CSRF_FAILURE_VIEW = "kjerne.views.csrf_feil"

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # Felles maler: base.html og felles/ (AD-15, AD-21)
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                # Testmodus-banneret på alle sider (FR-9, AD-14)
                "kjerne.context_processors.testmodus",
                # siste_steg til fremdriftslinjen, regnet ut ett sted (AD-22)
                "analyse.context_processors.fremdrift",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"


# Database: SQLite i én fil, med secure_delete satt i kjerne/database.py (AD-19)

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
        # IMMEDIATE tar skrivelåsen ved starten av transaksjonen, så to
        # samtidige skrivinger venter på hverandre i stedet for å gi
        # «database is locked» (Ole i #104).
        "OPTIONS": {"transaction_mode": "IMMEDIATE"},
    }
}


# Brukere (AD-11): e-post som brukernavn, og bare minstelengde på passordet
# fordi FR-12 sier «ingen andre passordregler». Passord hashes med PBKDF2.

AUTH_USER_MODEL = "kontoer.Bruker"

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "kontoer.validering.MinimumLengdeUtenMellomrom",
        "OPTIONS": {"min_length": PASSORD_MIN},
    },
]

# Innlogging (FR-13, FR-14, AD-10, AD-22). Sider med brukerdata sender til
# Logg inn. Etter innlogging går brukeren til `/`, som sender videre til
# steget brukeren står i (story 2.2).
LOGIN_URL = "kontoer:logg_inn"
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "kontoer:logg_inn"

# Standardverdiene, satt med vilje: kjerne.mellomvare.UtloptOktMellomvare
# regner med at økter ligger i databasen og meldinger i en kake først.
SESSION_ENGINE = "django.contrib.sessions.backends.db"
MESSAGE_STORAGE = "django.contrib.messages.storage.fallback.FallbackStorage"


# Språk og tid (AD-14, NFR-8)

LANGUAGE_CODE = "nb"
TIME_ZONE = "Europe/Oslo"
USE_I18N = True
USE_TZ = True


# Statiske filer (AD-15)

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]


# Opplasting (AD-9): opplastede filer holdes bare i minnet, så en CV aldri
# skrives ukryptert til en midlertidig fil. TemporaryFileUploadHandler er
# derfor ikke med. Django sammenligner grensen med hele forespørselen, ikke
# bare fila, så den er CV_FIL_MAKS_BYTE pluss 1 MB til resten av skjemaet.
# En større forespørsel gir ingen fil i request.FILES.

FILE_UPLOAD_HANDLERS = ["django.core.files.uploadhandler.MemoryFileUploadHandler"]
FILE_UPLOAD_MAX_MEMORY_SIZE = CV_FIL_MAKS_BYTE + 1024 * 1024


# Logging (AD-9): pdfminer, som pdfplumber bruker, logger biter av PDF-en
# (for eksempel tekst fra fila) på DEBUG-nivå. Dokumentinnhold skal aldri i
# loggen, så disse loggerne sendes til en NullHandler og videre til ingen
# (story 2.2). Ellers gjelder Djangos standard.

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"ingen": {"class": "logging.NullHandler"}},
    "loggers": {
        navn: {"handlers": ["ingen"], "level": "CRITICAL", "propagate": False}
        for navn in ("pdfminer", "pdfplumber")
    },
}

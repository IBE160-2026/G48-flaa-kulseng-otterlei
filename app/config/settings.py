"""Innstillingene til appen (FR-9, NFR-1, NFR-3, AD-11, AD-14, AD-19).

Dette er det eneste stedet som leser miljøvariabler (AD-14). De leses fra
app/.env med python-dotenv. Variabler som allerede finnes i miljøet,
overskrives ikke, så testinnstillingene (settings_test.py) kan sette sine egne
verdier først.
"""

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


SANNE_VERDIER = {"true", "1", "ja", "yes", "on"}


def _tekst(navn: str, standard: str = "") -> str:
    """Verdien til en variabel. Mangler den eller er tom, brukes standarden."""
    return os.getenv(navn, "").strip() or standard


def _sann(navn: str, standard: str) -> bool:
    return _tekst(navn, standard).lower() in SANNE_VERDIER


def _pakrevd(navn: str) -> str:
    """Henter en nøkkel appen ikke kan starte uten (AD-14)."""
    verdi = _tekst(navn)
    if not verdi:
        raise ImproperlyConfigured(
            f"{navn} mangler i app/.env. Kjør `python lag_env.py` fra mappen "
            "app/ for å lage .env med nye nøkler. Finnes app/.env allerede, "
            f"legger du inn {navn} der, eller sletter app/.env og "
            "app/db.sqlite3 og kjører `python lag_env.py` igjen. "
            "Se «Kom i gang» i README."
        )
    return verdi


# Hemmeligheter og modus (AD-14)

SECRET_KEY = _pakrevd("DJANGO_SECRET_KEY")
KRYPTERINGSNOKKEL = _pakrevd("KRYPTERINGSNOKKEL")
ANTHROPIC_API_KEY = _tekst("ANTHROPIC_API_KEY")
KI_MODELL = _tekst("KI_MODELL", "claude-opus-5-5")

# Sann når TESTMODUS er true (eller 1, ja, yes, on) eller API-nøkkelen er tom. Bare
# kjerne.testmodus.er_testmodus() leser verdien (FR-9, AD-14).
TESTMODUS = _sann("TESTMODUS", "false") or not ANTHROPIC_API_KEY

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
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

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
    }
}


# Brukere (AD-11): e-post som brukernavn, og bare minstelengde på passordet
# fordi FR-12 sier «ingen andre passordregler». Passord hashes med PBKDF2.

AUTH_USER_MODEL = "kontoer.Bruker"

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 8},
    },
]


# Språk og tid (AD-14, NFR-8)

LANGUAGE_CODE = "nb"
TIME_ZONE = "Europe/Oslo"
USE_I18N = True
USE_TZ = True


# Statiske filer (AD-15)

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]

"""FR-9, NFR-1, NFR-2, NFR-3, AD-9, AD-11, AD-14, AD-15, AD-17, AD-18, AD-19: oppsett og innstillinger."""

import json
from importlib.metadata import version

import django
import pytest
from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.http import HttpResponse
from django.test import override_settings
from django.urls import path

from kjerne.grenser import CV_FIL_MAKS_BYTE
from tests.underprosess import APP_DIR, STANDARD_MILJO, kjor_python

# Arkitekturen §4 (issue #17 og #29)
VERSJONER = {
    "Django": "6.1.3",
    "anthropic": "2.8.0",
    "cryptography": "50.0.2",
    "pdfplumber": "0.11.10",
    "fpdf2": "2.9.0",
    "fonttools": "4.68.0",
    "pydantic": "2.14.3",
    "python-dotenv": "1.2.4",
    "pytest": "9.2.0",
    "pytest-django": "4.14.0",
    "pytest-socket": "0.8.1",
}

# AD-14: variablene i .env.example og verdiene der
ENV_EKSEMPEL = {
    "DJANGO_SECRET_KEY": "",
    "DJANGO_DEBUG": "true",
    "KRYPTERINGSNOKKEL": "",
    "ANTHROPIC_API_KEY": "",
    "KI_MODELL": "claude-opus-5-5",
    "TESTMODUS": "false",
}


def innstillinger_uten_testkjoring(monkeypatch, **miljo: str) -> dict:
    """Henter innstillinger fra config.settings i en egen prosess.

    Testkjøringen endrer noen innstillinger (database i minnet, «testserver» i
    ALLOWED_HOSTS), så de sjekkes slik appen faktisk starter.
    """
    kode = (
        "import json, django; django.setup(); from django.conf import settings as s; "
        "print(json.dumps({'ALLOWED_HOSTS': s.ALLOWED_HOSTS, "
        "'ENGINE': s.DATABASES['default']['ENGINE'], "
        "'NAME': str(s.DATABASES['default']['NAME']), 'BASE_DIR': str(s.BASE_DIR), "
        "'DEBUG': s.DEBUG, 'KI_MODELL': s.KI_MODELL}))"
    )
    resultat = kjor_python(monkeypatch, "-c", kode, **miljo)
    assert resultat.returncode == 0, resultat.stderr
    return json.loads(resultat.stdout)


def les_requirements() -> dict[str, str]:
    pakker = {}
    for linje in (APP_DIR / "requirements.txt").read_text(encoding="utf-8").splitlines():
        linje = linje.split("#", 1)[0].strip()
        if linje:
            assert "==" in linje, f"Versjonen er ikke låst: {linje}"
            navn, versjon = linje.split("==")
            pakker[navn.strip()] = versjon.strip()
    return pakker


def test_requirements_har_laste_versjoner_fra_arkitekturen():
    assert les_requirements() == VERSJONER


def test_testene_kjorer_mot_django_6_1_med_pytest_django():
    # Issue #17: pytest-django 4.14.0 skal virke med Django 6.1.
    assert django.VERSION[:2] == (6, 1)
    assert version("pytest-django") == "4.14.0"


def test_env_eksempel_har_variablene_i_ad14():
    verdier = {}
    for linje in (APP_DIR / ".env.example").read_text(encoding="utf-8").splitlines():
        if linje.strip() and not linje.lstrip().startswith("#"):
            navn, verdi = linje.split("=", 1)
            verdier[navn.strip()] = verdi.strip()
    assert verdier == ENV_EKSEMPEL


def test_innstillinger_fra_ad14(monkeypatch):
    assert settings.LANGUAGE_CODE == "nb"
    assert settings.TIME_ZONE == "Europe/Oslo"
    assert settings.USE_TZ is True
    appen = innstillinger_uten_testkjoring(monkeypatch)
    assert appen["ALLOWED_HOSTS"] == ["localhost", "127.0.0.1"]
    assert appen["DEBUG"] is True
    assert settings.KI_MODELL == "claude-opus-5-5"
    assert settings.ANTHROPIC_API_KEY == ""


def test_brukermodell_og_passordregler_fra_ad11():
    assert settings.AUTH_USER_MODEL == "kontoer.Bruker"
    assert settings.AUTH_PASSWORD_VALIDATORS == [
        {
            "NAME": "kontoer.validering.MinimumLengdeUtenMellomrom",
            "OPTIONS": {"min_length": 8},
        }
    ]


def test_sqlite_i_app_mappen_fra_ad19(monkeypatch):
    appen = innstillinger_uten_testkjoring(monkeypatch)
    assert appen["ENGINE"] == "django.db.backends.sqlite3"
    assert appen["NAME"] == str(APP_DIR / "db.sqlite3")
    assert appen["BASE_DIR"] == str(APP_DIR)


def test_ingen_django_admin():
    assert "django.contrib.admin" not in settings.INSTALLED_APPS


@pytest.mark.parametrize("navn", ["DJANGO_SECRET_KEY", "KRYPTERINGSNOKKEL"])
def test_appen_starter_ikke_uten_nokkel(monkeypatch, navn):
    resultat = kjor_python(monkeypatch, "manage.py", "check", **{navn: ""})
    assert resultat.returncode != 0
    assert "ImproperlyConfigured" in resultat.stderr
    assert navn in resultat.stderr
    assert "python lag_env.py" in resultat.stderr
    assert "Finnes app/.env allerede" in resultat.stderr


@pytest.mark.parametrize(
    "nokkel",
    [
        STANDARD_MILJO["KRYPTERINGSNOKKEL"][:-4],  # Avkortet
        "tull",
        "MDEyMzQ1Njc4OWFiY2RlZg==",  # Gyldig base64, men bare 16 byte
        "æøå" * 15,
    ],
)
def test_appen_starter_ikke_med_ugyldig_krypteringsnokkel(monkeypatch, nokkel):
    # Issue #56: en ugyldig nøkkel stopper appen med samme hjelp som når den mangler.
    resultat = kjor_python(monkeypatch, "manage.py", "check", KRYPTERINGSNOKKEL=nokkel)
    assert resultat.returncode != 0
    assert "ImproperlyConfigured" in resultat.stderr
    assert "KRYPTERINGSNOKKEL i app/.env er ikke en gyldig Fernet-nøkkel" in resultat.stderr
    assert "python lag_env.py" in resultat.stderr
    assert "Finnes app/.env allerede" in resultat.stderr


def view_som_tar_imot_fil(request):
    fil = request.FILES["cv"]
    return HttpResponse(f"{type(fil).__name__} {fil.size}")


urlpatterns = [path("last-opp/", view_som_tar_imot_fil)]


@pytest.mark.urls(__name__)
def test_cv_pa_maksstorrelsen_holdes_i_minnet(client):
    # AD-9: en CV på CV_FIL_MAKS_BYTE skrives aldri ukryptert til en midlertidig fil.
    fil = SimpleUploadedFile("cv.pdf", b"%PDF-" + b"x" * (CV_FIL_MAKS_BYTE - 5))
    svar = client.post("/last-opp/", {"cv": fil})
    assert svar.status_code == 200
    assert svar.content.decode("utf-8") == f"InMemoryUploadedFile {CV_FIL_MAKS_BYTE}"


def test_ingen_opplasting_til_midlertidig_fil():
    assert settings.FILE_UPLOAD_HANDLERS == [
        "django.core.files.uploadhandler.MemoryFileUploadHandler"
    ]
    assert "django.core.files.uploadhandler.TemporaryFileUploadHandler" not in (
        settings.FILE_UPLOAD_HANDLERS
    )


def test_appene_fra_story_0_4_er_installert():
    for app in ("dokumenter", "analyse", "ki"):
        assert app in settings.INSTALLED_APPS
    assert "nokkelord" not in settings.INSTALLED_APPS  # Ren Python-pakke (AD-2)


def test_tom_debug_og_ki_modell_gir_standardverdiene(monkeypatch):
    appen = innstillinger_uten_testkjoring(monkeypatch, DJANGO_DEBUG="", KI_MODELL="")
    assert appen["DEBUG"] is True
    assert appen["KI_MODELL"] == "claude-opus-5-5"


def test_appen_starter_uten_api_nokkel(monkeypatch):
    resultat = kjor_python(monkeypatch, "manage.py", "check", ANTHROPIC_API_KEY="")
    assert resultat.returncode == 0, resultat.stderr


@override_settings(DEBUG=True)
def test_forsiden_sender_besokende_til_logg_inn(client):
    # Fra story 2.2 sender / til steget brukeren står i, og besøkende til
    # Logg inn (AD-22), i stedet for Djangos velkomstside.
    svar = client.get("/", follow=True)
    assert svar.redirect_chain == [("/logg-inn/?next=/", 302)]
    html = svar.content.decode("utf-8")
    assert "<h1>Logg inn</h1>" in html
    assert "Installasjonen var vellykket" not in html


def test_maler_og_statiske_filer_fra_ad15():
    assert APP_DIR / "templates" in settings.TEMPLATES[0]["DIRS"]
    assert "kjerne.context_processors.testmodus" in (
        settings.TEMPLATES[0]["OPTIONS"]["context_processors"]
    )
    assert settings.STATICFILES_DIRS == [APP_DIR / "static"]

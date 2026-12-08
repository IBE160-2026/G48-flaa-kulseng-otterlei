"""AD-2, AD-3, AD-14, AD-17, NFR-10: arkitekturregler som sjekkes i all Python-kode i app/.

- Miljøvariabler leses bare i config/settings*.py (AD-14). lag_env.py lager
  .env, men leser ingen miljøvariabler.
  manage.py, config/wsgi.py og config/asgi.py får bare sette standardverdien
  for DJANGO_SETTINGS_MODULE, slik Django krever.
- settings.TESTMODUS leses bare i kjerne/testmodus.py (AD-14).
- nokkelord/ er ren Python og importerer ikke Django (AD-2).
- ki/ har ingen modeller og importerer ikke modeller fra andre apper (AD-2).
- dokumenter/ importerer aldri ki eller analyse (AD-2).
- kontoer/ importerer ingen andre apper enn kjerne (AD-2).
- Views importerer aldri ki, nokkelord, anthropic eller cryptography (AD-2).
- Ingen skriver `from ki import hent_klient`, så testene kan bytte klienten
  ett sted (AD-3). Bare ki/__init__.py og fiksturen falsk_ki i conftest.py
  bruker `_overstyring` (AD-17).

Importreglene sjekkes med ast, så tekst i docstringer ikke gir treff.

Denne fila hoppes over i søket, fordi mønstrene står i den.
"""

import ast
import re
from fnmatch import fnmatch
from pathlib import Path

from tests.underprosess import APP_DIR

DENNE_FILA = Path(__file__).resolve()

MILJO = re.compile(r"\bos\.environ\b|\b(?:os\.)?(?:getenv|putenv|unsetenv)\b|\bimport\s+[^\n]*\benviron\b")
MILJO_TILLATT = ["config/settings*.py"]
DJANGO_OPPSTART = {"manage.py", "config/wsgi.py", "config/asgi.py"}
DJANGO_OPPSTART_LINJE = 'os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")'

TESTMODUS = re.compile(r"""\bsettings\s*\.\s*TESTMODUS\b|getattr\(\s*settings\s*,\s*["']TESTMODUS""")
TESTMODUS_TILLATT = {"kjerne/testmodus.py"}

OVERSTYRING = re.compile(r"\b_overstyring\b")


def python_filer() -> dict[str, str]:
    """Alle .py-filer i app/ utenom skjulte mapper (som .venv) og denne fila."""
    filer = {}
    for sti in APP_DIR.rglob("*.py"):
        relativ = sti.relative_to(APP_DIR)
        if any(del_.startswith(".") or del_ in {"venv", "env"} for del_ in relativ.parts):
            continue
        if sti.resolve() == DENNE_FILA:
            continue
        filer[relativ.as_posix()] = sti.read_text(encoding="utf-8")
    return filer


def treff(monster: re.Pattern, kilde: str) -> list[str]:
    return [linje.strip() for linje in kilde.splitlines() if monster.search(linje)]


def test_soket_finner_filene():
    filer = python_filer()
    assert "config/settings.py" in filer
    assert "kjerne/testmodus.py" in filer
    assert not any(navn.startswith(".venv") for navn in filer)


def test_miljovariabler_leses_bare_i_settings():
    brudd = {}
    for navn, kilde in python_filer().items():
        linjer = treff(MILJO, kilde)
        if not linjer or any(fnmatch(navn, monster) for monster in MILJO_TILLATT):
            continue
        if navn in DJANGO_OPPSTART:
            linjer = [linje for linje in linjer if linje != DJANGO_OPPSTART_LINJE]
        if linjer:
            brudd[navn] = linjer
    assert brudd == {}


def test_settings_testmodus_leses_bare_i_kjerne_testmodus():
    filer = python_filer()
    brudd = {
        navn: treff(TESTMODUS, kilde)
        for navn, kilde in filer.items()
        if navn not in TESTMODUS_TILLATT and treff(TESTMODUS, kilde)
    }
    assert brudd == {}
    assert treff(TESTMODUS, filer["kjerne/testmodus.py"])


def importer(kilde: str) -> list[tuple[str, list[str]]]:
    """(modul, navn) for hver import i kilden. `import a.b` gir ("a.b", [])."""
    funnet = []
    for node in ast.walk(ast.parse(kilde)):
        if isinstance(node, ast.Import):
            funnet.extend((alias.name, []) for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            modul = "." * node.level + (node.module or "")
            funnet.append((modul, [alias.name for alias in node.names]))
    return funnet


def toppmodul(modul: str) -> str:
    return modul.split(".")[0]


def test_nokkelord_importerer_ikke_django():
    filer = {navn: kilde for navn, kilde in python_filer().items() if navn.startswith("nokkelord/")}
    assert "nokkelord/modeller.py" in filer
    brudd = {
        navn: moduler
        for navn, kilde in filer.items()
        if (moduler := [m for m, _ in importer(kilde) if toppmodul(m) == "django"])
    }
    assert brudd == {}


def test_ki_har_ingen_modeller():
    assert not (APP_DIR / "ki" / "models.py").exists()
    brudd = {
        navn: moduler
        for navn, kilde in python_filer().items()
        if navn.startswith("ki/")
        and (
            moduler := [
                m for m, navnene in importer(kilde) if m.endswith(".models") or "models" in navnene
            ]
        )
    }
    assert brudd == {}


def test_dokumenter_importerer_ikke_ki_eller_analyse():
    filer = {navn: kilde for navn, kilde in python_filer().items() if navn.startswith("dokumenter/")}
    assert "dokumenter/pdf_innlesing.py" in filer
    brudd = {
        navn: moduler
        for navn, kilde in filer.items()
        if (moduler := [m for m, _ in importer(kilde) if toppmodul(m) in {"ki", "analyse"}])
    }
    assert brudd == {}


def test_kontoer_importerer_ingen_andre_apper():
    andre_apper = {"dokumenter", "analyse", "ki", "nokkelord", "eksport"}
    filer = {navn: kilde for navn, kilde in python_filer().items() if navn.startswith("kontoer/")}
    assert "kontoer/models.py" in filer
    brudd = {
        navn: moduler
        for navn, kilde in filer.items()
        if (moduler := [m for m, _ in importer(kilde) if toppmodul(m) in andre_apper])
    }
    assert brudd == {}


def test_views_importerer_ikke_ki_nokkelord_anthropic_eller_cryptography():
    forbudt = {"ki", "nokkelord", "anthropic", "cryptography"}
    brudd = {
        navn: moduler
        for navn, kilde in python_filer().items()
        if Path(navn).name == "views.py"
        and (moduler := [m for m, _ in importer(kilde) if toppmodul(m) in forbudt])
    }
    assert brudd == {}


def test_hent_klient_kalles_alltid_gjennom_modulen():
    brudd = {
        navn
        for navn, kilde in python_filer().items()
        for modul, navnene in importer(kilde)
        if modul == "ki" and "hent_klient" in navnene
    }
    assert brudd == set()


def test_bare_falsk_ki_bytter_klienten():
    tillatt = {"ki/__init__.py", "conftest.py"}
    brudd = {
        navn
        for navn, kilde in python_filer().items()
        if OVERSTYRING.search(kilde) and navn not in tillatt
    }
    assert brudd == set()
    assert OVERSTYRING.search(python_filer()["conftest.py"])

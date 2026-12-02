"""AD-14, AD-17, NFR-10: arkitekturregler som sjekkes i all Python-kode i app/.

- Miljøvariabler leses bare i config/settings*.py (AD-14). lag_env.py lager
  .env, men leser ingen miljøvariabler.
  manage.py, config/wsgi.py og config/asgi.py får bare sette standardverdien
  for DJANGO_SETTINGS_MODULE, slik Django krever.
- settings.TESTMODUS leses bare i kjerne/testmodus.py (AD-14).

Denne fila hoppes over i søket, fordi mønstrene står i den.
"""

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

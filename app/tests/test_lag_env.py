"""NFR-1, NFR-3, AD-14: lag_env.py lager .env med nye nøkler og overskriver den aldri."""

import shutil
import sys

import pytest
from cryptography.fernet import Fernet

import lag_env
from tests.underprosess import APP_DIR


def les_env(sti) -> dict[str, str]:
    verdier = {}
    for linje in sti.read_text(encoding="utf-8").splitlines():
        if linje.strip() and not linje.lstrip().startswith("#"):
            navn, verdi = linje.split("=", 1)
            verdier[navn.strip()] = verdi.strip()
    return verdier


@pytest.fixture
def mappe(tmp_path):
    shutil.copy(APP_DIR / ".env.example", tmp_path / ".env.example")
    return tmp_path


def test_lager_env_med_nye_nokler(mappe):
    assert lag_env.lag_env(mappe) is True

    eksempel = les_env(mappe / ".env.example")
    env = les_env(mappe / ".env")
    assert env.keys() == eksempel.keys()
    assert len(env["DJANGO_SECRET_KEY"]) >= 50
    Fernet(env["KRYPTERINGSNOKKEL"].encode("ascii"))  # gyldig Fernet-nøkkel
    for navn in eksempel.keys() - {"DJANGO_SECRET_KEY", "KRYPTERINGSNOKKEL"}:
        assert env[navn] == eksempel[navn]


@pytest.mark.skipif(sys.platform == "win32", reason="Windows har ikke Unix-rettigheter")
def test_env_kan_bare_leses_av_eieren(mappe):
    lag_env.lag_env(mappe)
    assert (mappe / ".env").stat().st_mode & 0o777 == 0o600


def test_kommentarene_kopieres_som_de_star(mappe):
    lag_env.lag_env(mappe)
    eksempel = (mappe / ".env.example").read_text(encoding="utf-8").splitlines()
    env = (mappe / ".env").read_text(encoding="utf-8").splitlines()
    assert [l for l in env if l.startswith("#")] == [l for l in eksempel if l.startswith("#")]


def test_nye_nokler_hver_gang(tmp_path):
    forste, andre = tmp_path / "1", tmp_path / "2"
    for mappe in (forste, andre):
        mappe.mkdir()
        shutil.copy(APP_DIR / ".env.example", mappe / ".env.example")
        lag_env.lag_env(mappe)
    a, b = les_env(forste / ".env"), les_env(andre / ".env")
    assert a["DJANGO_SECRET_KEY"] != b["DJANGO_SECRET_KEY"]
    assert a["KRYPTERINGSNOKKEL"] != b["KRYPTERINGSNOKKEL"]


def test_overskriver_aldri_env_som_finnes(mappe):
    (mappe / ".env").write_text("KRYPTERINGSNOKKEL=gammel\n", encoding="utf-8")
    assert lag_env.lag_env(mappe) is False
    assert (mappe / ".env").read_text(encoding="utf-8") == "KRYPTERINGSNOKKEL=gammel\n"


def test_main_forklarer_hvorfor_env_ikke_overskrives(mappe, monkeypatch, capsys):
    monkeypatch.setattr(lag_env, "APP_DIR", mappe)

    lag_env.main()
    assert "Laget .env" in capsys.readouterr().out
    innhold = (mappe / ".env").read_text(encoding="utf-8")

    lag_env.main()  # avslutter normalt, altså med kode 0
    utskrift = capsys.readouterr().out
    assert "finnes allerede" in utskrift
    assert "uleselige" in utskrift
    assert (mappe / ".env").read_text(encoding="utf-8") == innhold


def test_bruker_bare_standardbiblioteket():
    # Skriptet må virke før `pip install -r requirements.txt` (AD-14).
    kilde = (APP_DIR / "lag_env.py").read_text(encoding="utf-8")
    importer = {l.split()[1].split(".")[0] for l in kilde.splitlines()
                if l.startswith(("import ", "from "))}
    assert importer <= {"base64", "os", "secrets", "pathlib"}

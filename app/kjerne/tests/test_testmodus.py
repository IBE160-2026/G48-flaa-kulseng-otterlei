"""FR-9, AD-14: testmodus er på når TESTMODUS=true eller API-nøkkelen er tom."""

import pytest

from kjerne.testmodus import er_testmodus
from tests.underprosess import kjor_python

SJEKK_TESTMODUS = (
    "import django; django.setup(); "
    "from kjerne.testmodus import er_testmodus; print(er_testmodus())"
)


def test_testene_kjorer_alltid_i_testmodus():
    assert er_testmodus() is True


@pytest.mark.parametrize(
    ("api_nokkel", "testmodus", "forventet"),
    [
        ("", "false", "True"),  # Ingen API-nøkkel
        ("   ", "false", "True"),  # Bare mellomrom regnes som tom
        ("sk-ant-falsk-nokkel", "false", "False"),  # API-nøkkel satt
        ("sk-ant-falsk-nokkel", "true", "True"),  # Tvunget testmodus
        ("sk-ant-falsk-nokkel", "TRUE", "True"),
        ("sk-ant-falsk-nokkel", "1", "True"),  # 1, ja, yes og on regnes som sann
        ("sk-ant-falsk-nokkel", "ja", "True"),
        ("sk-ant-falsk-nokkel", "", "False"),  # Tom gir standarden false
    ],
)
def test_testmodus_etter_miljoet(monkeypatch, api_nokkel, testmodus, forventet):
    resultat = kjor_python(
        monkeypatch,
        "-c",
        SJEKK_TESTMODUS,
        ANTHROPIC_API_KEY=api_nokkel,
        TESTMODUS=testmodus,
    )
    assert resultat.returncode == 0, resultat.stderr
    assert resultat.stdout.strip() == forventet

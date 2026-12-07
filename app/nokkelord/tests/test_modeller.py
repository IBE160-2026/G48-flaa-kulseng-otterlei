"""AD-7: typene i nøkkelordanalysen. Testene bruker ikke databasen (AD-17)."""

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from nokkelord.modeller import Nokkelord, Nokkelordresultat

ORDLISTE = Path(__file__).resolve().parent.parent / "ordliste.json"


def test_nokkelord_har_standardverdier():
    ord = Nokkelord(grunnform="Python")
    assert ord.synonymer == []
    assert ord.skiller_store_og_sma is False


def test_hele_ordlisten_kan_leses_som_nokkelord():
    oppforinger = json.loads(ORDLISTE.read_text(encoding="utf-8"))["nokkelord"]
    nokkelord = [Nokkelord.model_validate(oppforing) for oppforing in oppforinger]
    assert len(nokkelord) == len(oppforinger) > 0
    react = next(ord for ord in nokkelord if ord.grunnform == "React")
    assert react.skiller_store_og_sma is True


def test_resultatet_har_funnet_mangler_og_andel():
    resultat = Nokkelordresultat(funnet=["Git", "Python"], mangler=["SQL"], andel=2 / 3)
    assert resultat.funnet == ["Git", "Python"]
    assert resultat.mangler == ["SQL"]
    assert resultat.andel == pytest.approx(0.667, abs=0.001)


@pytest.mark.parametrize("andel", [0.0, 1.0])
def test_andelen_kan_vaere_0_og_1(andel):
    assert Nokkelordresultat(funnet=[], mangler=[], andel=andel).andel == andel


@pytest.mark.parametrize("andel", [-0.1, 1.1])
def test_andelen_er_fra_0_til_1(andel):
    with pytest.raises(ValidationError):
        Nokkelordresultat(funnet=[], mangler=[], andel=andel)

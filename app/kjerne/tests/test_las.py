"""AD-12, UX-DR31: ki_las(bruker_id) hindrer to KI-kall samtidig for samme bruker."""

import pytest

from kjerne import meldinger
from kjerne.feil import BrukerFeil
from kjerne.las import ki_las


def test_blokken_kjorer_og_laasen_slippes_etterpa():
    kjort = []
    with ki_las(1001):
        kjort.append(True)
    assert kjort == [True]
    with ki_las(1001):  # Ledig igjen
        pass


def test_laasen_slippes_ogsa_ved_unntak():
    with pytest.raises(RuntimeError):
        with ki_las(1002):
            raise RuntimeError("KI-kallet feilet")
    with ki_las(1002):
        pass


def test_opptatt_laas_gir_brukerfeil_med_meldingen():
    with ki_las(1003):
        with pytest.raises(BrukerFeil) as feil:
            with ki_las(1003):
                pass  # pragma: no cover
    assert feil.value.melding == meldinger.KI_OPPTATT
    assert feil.value.melding == "Du har allerede en forespørsel som jobber. Vent til den er ferdig."
    with ki_las(1003):  # Den ytre låsen er sluppet
        pass


def test_andre_brukere_pavirkes_ikke():
    with ki_las(1004):
        with ki_las(1005):
            pass

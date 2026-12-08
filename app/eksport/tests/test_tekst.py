"""FR-23, AD-8: oppdelingen av brevteksten i `eksport/tekst.py` (story 7.2).

Markdown (7.2) og PDF (7.3) bruker samme oppdeling. Fullt utkast deles i
avsnitt på én eller flere tomme linjer, og kun forslag i punkter på
linjeskift, der ett punkttegn («– », «- », «— », «• » eller «* ») først er
fjernet. Tomme deler tas bort. Teksten fra `analyse.tjenester.brevtekst`
deles tilbake i de samme avsnittene og punktene.
"""

import pytest

from analyse import tjenester
from analyse.models import Brev
from eksport.tekst import del_opp, normaliser_linjeskift
from kjerne.valg import Svarform


def test_normaliser_linjeskift_gjor_crlf_og_cr_om_til_lf():
    assert normaliser_linjeskift("a\r\nb\rc\nd") == "a\nb\nc\nd"
    assert normaliser_linjeskift("a\r\n\r\nb") == "a\n\nb"


def test_fullt_utkast_deles_pa_en_eller_flere_tomme_linjer():
    tekst = "Hei,\r\n\r\nJeg søker.\n\n\nHilsen Ærlig Øystein Ås"
    assert del_opp(tekst, Svarform.FULLT_UTKAST) == ["Hei,", "Jeg søker.", "Hilsen Ærlig Øystein Ås"]


def test_tomme_linjer_med_mellomrom_skiller_ogsa_avsnitt():
    assert del_opp("Første.\n  \t\nAndre.", Svarform.FULLT_UTKAST) == ["Første.", "Andre."]


def test_ett_linjeskift_inne_i_et_avsnitt_beholdes():
    assert del_opp("Hilsen\nEmma\n\nPS.", Svarform.FULLT_UTKAST) == ["Hilsen\nEmma", "PS."]


def test_kun_forslag_deles_pa_linjeskift_og_punkttegnet_fjernes():
    tekst = "– Nevn Python.\n- Nevn Git.\n\n– Spør om SQL?"
    assert del_opp(tekst, Svarform.KUN_FORSLAG) == ["Nevn Python.", "Nevn Git.", "Spør om SQL?"]


@pytest.mark.parametrize("tegn", ["–", "-", "—", "•", "*"])
def test_innlimte_punkttegn_fjernes(tegn):
    assert del_opp(f"{tegn} Nevn Python.\n{tegn}\tNevn Git.", Svarform.KUN_FORSLAG) == [
        "Nevn Python.",
        "Nevn Git.",
    ]


def test_punkter_uten_punkttegn_beholdes_som_de_er():
    assert del_opp("Nevn Python.\n-5 grader er kaldt.", Svarform.KUN_FORSLAG) == [
        "Nevn Python.",
        "-5 grader er kaldt.",
    ]


def test_bare_ett_punkttegn_fjernes():
    # «– – x» blir «– x», så teksten etter det første punkttegnet står slik den er.
    assert del_opp("– – Nevn Python.", Svarform.KUN_FORSLAG) == ["– Nevn Python."]


def test_punkter_far_ikke_cr_pa_slutten():
    assert del_opp("– En.\r\n– To.\r\n", Svarform.KUN_FORSLAG) == ["En.", "To."]


@pytest.mark.parametrize("svarform", [Svarform.FULLT_UTKAST, Svarform.KUN_FORSLAG])
@pytest.mark.parametrize("tekst", ["", "   ", "\r\n\r\n", " \n\t\n "])
def test_tom_tekst_gir_ingen_deler(svarform, tekst):
    assert del_opp(tekst, svarform) == []


def test_punkt_med_bare_punkttegn_tas_bort():
    assert del_opp("–\n- \n– Ekte punkt.", Svarform.KUN_FORSLAG) == ["Ekte punkt."]


def test_markdown_tegn_beholdes():
    # Filen skal ha hele teksten slik den står, uten escaping.
    assert del_opp("*Viktig* og #1 <b>", Svarform.FULLT_UTKAST) == ["*Viktig* og #1 <b>"]


@pytest.mark.parametrize(
    ("svarform", "felt", "deler"),
    [
        (Svarform.FULLT_UTKAST, {"avsnitt": ["Hei,\n\nSlik.", "Hilsen\nEmma"]}, ["Hei,\nSlik.", "Hilsen\nEmma"]),
        (Svarform.KUN_FORSLAG, {"punkter": ["Nevn\nPython.", "Git"]}, ["Nevn Python.", "Git"]),
    ],
)
def test_teksten_fra_steg_4_deles_tilbake_i_de_samme_delene(svarform, felt, deler):
    # Tekstfeltet fylles av analyse.tjenester.brevtekst, og eksporten deler det tilbake.
    tekst = tjenester.brevtekst(Brev(svarform=svarform, **felt))
    assert del_opp(tekst, svarform) == deler

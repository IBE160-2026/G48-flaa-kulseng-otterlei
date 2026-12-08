"""FR-23, AD-8: `lag_markdown` og filnavnene i `eksport/markdown.py` (story 7.2)."""

from eksport.markdown import FILNAVN, lag_markdown
from kjerne.valg import Svarform


def test_avsnitt_skilles_med_en_tom_linje_og_filen_slutter_med_linjeskift():
    deler = ["Hei,", "Jeg søker.", "Hilsen Ærlig Øystein Ås"]
    assert lag_markdown(deler, Svarform.FULLT_UTKAST) == "Hei,\n\nJeg søker.\n\nHilsen Ærlig Øystein Ås\n"


def test_linjeskift_inne_i_et_avsnitt_blir_hardt_linjeskift():
    # Ett linjeskift er et mykt linjeskift i Markdown, og linjene ville blitt slått sammen.
    assert lag_markdown(["Hei,", "Hilsen\nEmma"], Svarform.FULLT_UTKAST) == "Hei,\n\nHilsen  \nEmma\n"


def test_punkter_blir_en_punktliste():
    deler = ["Nevn Python.", "Nevn Git.", "Spør om SQL?"]
    assert lag_markdown(deler, Svarform.KUN_FORSLAG) == "- Nevn Python.\n- Nevn Git.\n- Spør om SQL?\n"


def test_teksten_escapes_ikke():
    assert lag_markdown(["*Viktig* #1 <b>_x_</b>"], Svarform.FULLT_UTKAST) == "*Viktig* #1 <b>_x_</b>\n"


def test_filnavnene_folger_svarformen():
    assert FILNAVN == {
        Svarform.FULLT_UTKAST: "soknadsbrev.md",
        Svarform.KUN_FORSLAG: "brevforslag.md",
    }

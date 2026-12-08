"""FR-23, NFR-1, AD-10, AD-13: `lag_pdf` og filnavnene i `eksport/pdf.py` (story 7.3).

PDF-en leses med `pdfplumber`, som i `dokumenter/pdf_innlesing.py`. Fullt
utkast gir avsnitt med luft mellom og linjeskift inne i et avsnitt, og kun
forslag en punktliste med «•» og hengende innrykk. Tegn som mangler i
DejaVu Sans, faller bort uten krasj og uten logg. `lang` og tittelen står i
metadataene, uten navn.
"""

import io
import logging

import pdfplumber
import pytest

from eksport.pdf import FILNAVN, lag_pdf
from eksport.tekst import del_opp
from kjerne.grenser import BREV_MAKS
from kjerne.valg import Svarform

SPESIALTEGN = "Hei – «sitat» “quote” ’ • æøå"


def les(innhold: bytes) -> pdfplumber.PDF:
    return pdfplumber.open(io.BytesIO(innhold))


def tekst(innhold: bytes) -> str:
    with les(innhold) as pdf:
        return "\n".join(side.extract_text() for side in pdf.pages)


def linjer(innhold: bytes) -> list[dict]:
    """Linjene på første side med tekst, `x0` og `top`."""
    with les(innhold) as pdf:
        return pdf.pages[0].extract_text_lines()


def test_pdf_en_er_a4_og_starter_med_pdf():
    innhold = lag_pdf(["Hei."], Svarform.FULLT_UTKAST, "nb")
    assert isinstance(innhold, bytes)
    assert innhold.startswith(b"%PDF-")
    with les(innhold) as pdf:
        side = pdf.pages[0]
        # A4 er 595 × 842 punkter.
        assert (round(side.width), round(side.height)) == (595, 842)


def test_fullt_utkast_har_alle_tegnene_og_linjeskiftet_i_avsnittet():
    deler = del_opp(f"{SPESIALTEGN}\r\n\r\nHilsen\nÆrlig Øystein Ås", Svarform.FULLT_UTKAST)
    innhold = lag_pdf(deler, Svarform.FULLT_UTKAST, "nb")
    assert tekst(innhold) == f"{SPESIALTEGN}\nHilsen\nÆrlig Øystein Ås"


def test_avsnittene_skilles_med_mer_luft_enn_linjeskiftet():
    innhold = lag_pdf(["Hei,", "Hilsen\nEmma"], Svarform.FULLT_UTKAST, "nb")
    hei, hilsen, emma = linjer(innhold)
    assert [hei["text"], hilsen["text"], emma["text"]] == ["Hei,", "Hilsen", "Emma"]
    luft_mellom_avsnitt = hilsen["top"] - hei["top"]
    linjeavstand = emma["top"] - hilsen["top"]
    assert luft_mellom_avsnitt > linjeavstand + 5


def test_ingen_overskrift_avsender_eller_dato():
    innhold = lag_pdf(["Hei."], Svarform.FULLT_UTKAST, "nb")
    assert tekst(innhold) == "Hei."


def test_kun_forslag_blir_punktliste_uten_doble_punkttegn():
    deler = del_opp("– Nevn Python.\n- Nevn Git.", Svarform.KUN_FORSLAG)
    innhold = lag_pdf(deler, Svarform.KUN_FORSLAG, "nb")
    assert tekst(innhold) == "• Nevn Python.\n• Nevn Git."


def test_punktene_har_hengende_innrykk():
    langt_punkt = " ".join(f"ord{nummer}" for nummer in range(1, 41))
    innhold = lag_pdf(["Kort.", langt_punkt], Svarform.KUN_FORSLAG, "nb")
    kort, langt, fortsettelse, *_ = linjer(innhold)
    assert kort["text"] == "• Kort."
    assert langt["text"].startswith("• ord1 ")
    assert kort["x0"] == pytest.approx(langt["x0"])
    # Neste linje i punktet starter med ordet etter det siste på linjen over,
    # under teksten og ikke under «•».
    siste = int(langt["text"].split()[-1].removeprefix("ord"))
    assert fortsettelse["text"].split()[0] == f"ord{siste + 1}"
    assert fortsettelse["x0"] > langt["x0"] + 10


def test_naer_grensen_gir_flere_sider_med_hele_teksten():
    ord_ = "Søknadsbrev med æ, ø og å. "
    avsnitt = (ord_ * 40).strip()
    tekstfelt = "\n\n".join([avsnitt] * (BREV_MAKS // (len(avsnitt) + 2)))
    assert BREV_MAKS - 1100 < len(tekstfelt) <= BREV_MAKS
    deler = del_opp(tekstfelt, Svarform.FULLT_UTKAST)
    innhold = lag_pdf(deler, Svarform.FULLT_UTKAST, "nb")
    with les(innhold) as pdf:
        assert len(pdf.pages) > 1
    # Linjeskiftene i PDF-en kommer der linjene brytes, så de sammenlignes som mellomrom.
    assert " ".join(tekst(innhold).split()) == " ".join(tekstfelt.split())


@pytest.mark.parametrize("skille", ["\t", "\x0b", "\x0c"])
def test_tabulator_og_sideskift_blir_mellomrom(skille):
    assert tekst(lag_pdf([f"Hei{skille}du"], Svarform.FULLT_UTKAST, "nb")) == "Hei du"


def test_langt_ord_uten_mellomrom_er_med():
    ord_ = "a" * 500
    assert "".join(tekst(lag_pdf([ord_], Svarform.FULLT_UTKAST, "nb")).split()) == ord_


@pytest.mark.parametrize("mangler", ["🦊", "中"])
def test_tegn_som_mangler_i_fonten_faller_bort_uten_logg(caplog, mangler):
    caplog.set_level(logging.DEBUG)
    innhold = lag_pdf([f"Hei {mangler} på deg.", "Hilsen Ås"], Svarform.FULLT_UTKAST, "nb")
    lest = tekst(innhold)
    assert mangler not in lest
    assert "Hei" in lest and "på deg." in lest and "Hilsen Ås" in lest
    assert mangler not in caplog.text
    assert mangler.encode("unicode-escape").decode() not in caplog.text
    assert not [post for post in caplog.records if post.name.startswith("fpdf.output")]
    # fontTools logger ellers glyfnavnene i brevet, altså tegnsettet (AD-10).
    assert not [post for post in caplog.records if "Glyph names" in post.getMessage()]


def test_emoji_som_finnes_i_fonten_er_med():
    assert tekst(lag_pdf(["Takk 😀 ✓"], Svarform.FULLT_UTKAST, "nb")) == "Takk 😀 ✓"


@pytest.mark.parametrize(
    ("svarform", "sprak", "tittel"),
    [
        (Svarform.FULLT_UTKAST, "nb", "Søknadsbrev"),
        (Svarform.KUN_FORSLAG, "en", "Brevforslag"),
    ],
)
def test_metadataene_har_lang_og_tittel_uten_navn(svarform, sprak, tittel):
    innhold = lag_pdf(["Hilsen Ærlig Øystein Ås"], svarform, sprak)
    with les(innhold) as pdf:
        assert pdf.doc.catalog["Lang"] == sprak.encode()
        assert pdf.metadata["Title"] == tittel
        assert pdf.doc.catalog["ViewerPreferences"]["DisplayDocTitle"] is True
        assert "Author" not in pdf.metadata
        assert "Ås" not in " ".join(str(verdi) for verdi in pdf.metadata.values())


def test_filnavnene_folger_svarformen():
    assert FILNAVN == {
        Svarform.FULLT_UTKAST: "soknadsbrev.pdf",
        Svarform.KUN_FORSLAG: "brevforslag.pdf",
    }

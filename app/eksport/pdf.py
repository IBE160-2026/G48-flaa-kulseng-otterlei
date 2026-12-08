"""Brevet som PDF (FR-23, NFR-1, AD-10, AD-13, story 7.3).

`lag_pdf(deler, svarform, sprak)` tar delene fra `eksport.tekst.del_opp` og
lager en A4-PDF med `fpdf2` og DejaVu Sans fra `eksport/fonter/`, uten
systembiblioteker (NFR-1, AD-13). Fullt utkast blir avsnitt skilt med luft,
og et linjeskift inne i et avsnitt (for eksempel «Hilsen» og navnet) beholdes.
Kun forslag blir en punktliste med «•» og hengende innrykk, så en lang linje
fortsetter under teksten og ikke under punkttegnet. Ingen overskrift,
avsender eller dato (story 7.4 er kuttet).

Metadataene er `lang` fra `Analyse.sprak` og tittelen «Søknadsbrev» eller
«Brevforslag», aldri navn, e-post eller ID. PDF-leseren viser tittelen i
vinduet i stedet for filnavnet (`DisplayDocTitle`).

Tabulator, vertikal tabulator og sideskift (`\\t`, `\\x0b`, `\\x0c`) blir
mellomrom, fordi DejaVu Sans ikke har tegn for dem, og «Hei\\tdu» ellers ville
blitt «Heidu». Det gjøres bare her, så Markdown beholder dem.

Tegn som mangler i fonten (for eksempel «🦊» og «中»), faller bort uten
krasj. `fpdf2` logger dem på `fpdf.output` med selve tegnene, og
`fontTools.subset` logger navnene på alle glyfene i brevet på INFO. Begge
deler kommer fra brevteksten, så begge loggerne dempes her, og teksten og
tegnsettet havner aldri i loggene (AD-10).

`FILNAVN` gir filnavnet etter `Brev.svarform`, aldri navn, e-post eller ID.
"""

import logging
from pathlib import Path

from fpdf import FPDF, ViewerPreferences

from kjerne.valg import Svarform

# fpdf2 logger tegn som mangler i fonten, med tegnene, på WARNING, og
# fontTools logger glyfnavnene i brevet på INFO (AD-10).
logging.getLogger("fpdf.output").setLevel(logging.ERROR)
logging.getLogger("fontTools.subset").setLevel(logging.WARNING)

# Tegn som DejaVu Sans mangler og som ellers ville limt ord sammen.
_MELLOMROM = str.maketrans({"\t": " ", "\x0b": " ", "\x0c": " "})

FONT = Path(__file__).resolve().parent / "fonter" / "DejaVuSans.ttf"

FILNAVN = {
    Svarform.FULLT_UTKAST: "soknadsbrev.pdf",
    Svarform.KUN_FORSLAG: "brevforslag.pdf",
}

TITTEL = {
    Svarform.FULLT_UTKAST: "Søknadsbrev",
    Svarform.KUN_FORSLAG: "Brevforslag",
}

MARG_MM = 25
SKRIFTSTORRELSE = 11
LINJEHOYDE_MM = 5.5
AVSNITTSLUFT_MM = 4
PUNKTLUFT_MM = 1.5
INNRYKK_MM = 6


def lag_pdf(deler: list[str], svarform: str, sprak: str) -> bytes:
    """Avsnittene eller punktene som A4-PDF med DejaVu Sans."""
    pdf = FPDF(format="A4")
    pdf.set_title(TITTEL[svarform])
    pdf.set_lang(sprak)
    pdf.viewer_preferences = ViewerPreferences(display_doc_title=True)
    pdf.set_margins(MARG_MM, MARG_MM, MARG_MM)
    pdf.set_auto_page_break(True, margin=MARG_MM)
    pdf.add_font("DejaVu", "", FONT)
    pdf.set_font("DejaVu", "", SKRIFTSTORRELSE)
    pdf.add_page()

    deler = [del_.translate(_MELLOMROM) for del_ in deler]
    if svarform == Svarform.KUN_FORSLAG:
        _skriv_punkter(pdf, deler)
    else:
        _skriv_avsnitt(pdf, deler)
    return bytes(pdf.output())


def _skriv_avsnitt(pdf: FPDF, avsnitt: list[str]) -> None:
    for nummer, tekst in enumerate(avsnitt):
        if nummer:
            pdf.ln(AVSNITTSLUFT_MM)
        pdf.multi_cell(0, LINJEHOYDE_MM, tekst, align="L", new_x="LMARGIN", new_y="NEXT")


def _skriv_punkter(pdf: FPDF, punkter: list[str]) -> None:
    for nummer, tekst in enumerate(punkter):
        if nummer:
            pdf.ln(PUNKTLUFT_MM)
        pdf.cell(INNRYKK_MM, LINJEHOYDE_MM, "•")
        pdf.multi_cell(
            pdf.epw - INNRYKK_MM, LINJEHOYDE_MM, tekst, align="L", new_x="LMARGIN", new_y="NEXT"
        )

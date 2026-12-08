"""Brevet som PDF (FR-23, NFR-1, AD-10, AD-13, story 7.3).

`lag_pdf(deler, svarform, sprak)` tar delene fra `eksport.tekst.del_opp` og
lager en A4-PDF med `fpdf2` og DejaVu Sans fra `eksport/fonter/`, uten
systembiblioteker (NFR-1, AD-13). Fullt utkast blir avsnitt skilt med luft,
og et linjeskift inne i et avsnitt (for eksempel «Hilsen» og navnet) beholdes.
Kun forslag blir en punktliste med «•» og hengende innrykk, så en lang linje
fortsetter under teksten og ikke under punkttegnet. Ingen overskrift,
avsender eller dato (story 7.4 er kuttet).

Metadataene er `lang` fra `Analyse.sprak` og tittelen «Søknadsbrev» eller
«Brevforslag», aldri navn, e-post eller ID.

Tegn som mangler i fonten (for eksempel «🦊» og «中»), faller bort uten
krasj. `fpdf2` logger dem på `fpdf.output` med selve tegnene, og det er tegn
fra brevteksten. Loggeren dempes derfor her, så teksten aldri havner i
loggene (AD-10).

`FILNAVN` gir filnavnet etter `Brev.svarform`, aldri navn, e-post eller ID.
"""

import logging
from pathlib import Path

from fpdf import FPDF

from kjerne.valg import Svarform

# fpdf2 logger tegn som mangler i fonten, med tegnene, på WARNING (AD-10).
logging.getLogger("fpdf.output").setLevel(logging.ERROR)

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
    pdf.set_margins(MARG_MM, MARG_MM, MARG_MM)
    pdf.set_auto_page_break(True, margin=MARG_MM)
    pdf.add_font("DejaVu", "", FONT)
    pdf.set_font("DejaVu", "", SKRIFTSTORRELSE)
    pdf.add_page()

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
        # Punkttegnet skal stå på samme side som starten av punktet.
        if pdf.will_page_break(LINJEHOYDE_MM):
            pdf.add_page()
        pdf.cell(INNRYKK_MM, LINJEHOYDE_MM, "•")
        pdf.multi_cell(
            pdf.epw - INNRYKK_MM, LINJEHOYDE_MM, tekst, align="L", new_x="LMARGIN", new_y="NEXT"
        )

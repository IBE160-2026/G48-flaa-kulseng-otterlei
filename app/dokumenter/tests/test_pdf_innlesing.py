"""FR-1, NFR-2, SM-2, AD-13: les_cv i dokumenter/pdf_innlesing.py.

Dekker matrisen i spec-en for story 2.1: én og to kolonner, datokolonne,
TXT med og uten BOM og som cp1252, feil filtype, for stor fil, PDF uten tekst,
ødelagt PDF og tom TXT. Story 2.2 la til TXT med NUL-byte og med BOM for
UTF-16 og UTF-32 (issue #91). Ordrekkefølgen sammenlignes med
`cv_kilde.txt`, der kulepunkt er «- » og PDF-en har «•».
"""

from pathlib import Path

import pdfplumber
import pytest
from django.conf import settings
from fpdf import FPDF

from dokumenter.pdf_innlesing import FeilFiltype, ForStorFil, InnlesingFeil, TomPDF, les_cv
from kjerne import meldinger
from kjerne.grenser import CV_FIL_MAKS_BYTE
from kjerne.tekst import normaliser
from testdata.lag_cv_pdf import lag_pdf

EKSEMPLER = Path(settings.EKSEMPLER_DIR)
MARKORER = {"-", "•", "[VENSTRE]", "[HØYRE]"}


def ordene(tekst: str) -> list[str]:
    """Ordene i teksten uten kulepunkt og kolonnemarkører."""
    return [o for o in tekst.split() if o not in MARKORER]


def kilde(par: str) -> str:
    return (EKSEMPLER / par / "cv_kilde.txt").read_text(encoding="utf-8")


def les_eksempel(par: str) -> str:
    return les_cv("cv.pdf", (EKSEMPLER / par / "cv.pdf").read_bytes())


def tom_side_pdf() -> bytes:
    pdf = FPDF()
    pdf.add_page()
    return bytes(pdf.output())


def pdf_med_tekst(plasser: list[tuple[float, float, str]]) -> bytes:
    """Én side med tekst på faste steder: (x, y, tekst) i mm."""
    pdf = FPDF()
    pdf.add_font("DejaVu", "", Path(settings.BASE_DIR) / "eksport" / "fonter" / "DejaVuSans.ttf")
    pdf.set_font("DejaVu", "", 10)
    pdf.add_page()
    for x, y, tekst in plasser:
        pdf.text(x, y, tekst)
    return bytes(pdf.output())


# PDF, én kolonne


@pytest.mark.parametrize("par", ["A", "D"])
def test_pdf_med_en_kolonne_gir_alle_ordene_i_samme_rekkefolge(par):
    assert ordene(les_eksempel(par)) == ordene(kilde(par))


# PDF, to kolonner


def c_i_deler() -> tuple[list[str], list[str], list[str]]:
    """Ordene i toppen, venstre og høyre kolonne i kilden til C."""
    linjer = kilde("C").splitlines()
    venstre_start = linjer.index("[VENSTRE]")
    hoyre_start = linjer.index("[HØYRE]")
    return (
        ordene("\n".join(linjer[:venstre_start])),
        ordene("\n".join(linjer[venstre_start + 1 : hoyre_start])),
        ordene("\n".join(linjer[hoyre_start + 1 :])),
    )


def test_pdf_med_to_kolonner_gir_toppen_sa_venstre_sa_hoyre():
    topp, venstre, hoyre = c_i_deler()
    assert ordene(les_eksempel("C")) == topp + venstre + hoyre


def test_venstre_og_hoyre_kolonne_i_c_er_sammenhengende_blokker():
    topp, venstre, hoyre = c_i_deler()
    ord_ = ordene(les_eksempel("C"))
    assert ord_[len(topp) : len(topp) + len(venstre)] == venstre
    assert ord_[len(topp) + len(venstre) :] == hoyre


def test_vanlig_extract_text_blander_kolonnene_i_c():
    """Viser at testen over måler noe: uten kolonnelesingen blir rekkefølgen feil."""
    with pdfplumber.open(EKSEMPLER / "C" / "cv.pdf") as pdf:
        blandet = "\n".join(side.extract_text() for side in pdf.pages)
    assert ordene(blandet) != ordene(kilde("C"))


# Datokolonne


def test_datokolonne_leses_linje_for_linje(tmp_path):
    """A uten FERDIGHETER: datoene til venstre og teksten til høyre er én kolonne."""
    tekst = kilde("A")
    uten_ferdigheter = tekst[: tekst.index("FERDIGHETER")].rstrip() + "\n"
    kildefil = tmp_path / "cv_kilde.txt"
    kildefil.write_text(uten_ferdigheter, encoding="utf-8")
    pdf = tmp_path / "cv.pdf"
    lag_pdf(kildefil, pdf)

    assert ordene(les_cv("cv.pdf", pdf.read_bytes())) == ordene(uten_ferdigheter)


def test_datokolonne_med_mellomrom_rundt_tankestreken_leses_linje_for_linje(tmp_path):
    """«2024 – 2027» er tre ord, men årstall og tankestrek teller ikke (gjennomgang 1)."""
    tekst = kilde("A")
    tekst = tekst[: tekst.index("FERDIGHETER")].rstrip() + "\n"
    for dato in ["2024–2027", "2021–2024", "2024–nå", "2026–2027"]:
        tekst = tekst.replace(dato, dato.replace("–", " – "))
    assert "2024 – 2027  Bachelor" in tekst
    kildefil = tmp_path / "cv_kilde.txt"
    kildefil.write_text(tekst, encoding="utf-8")
    pdf = tmp_path / "cv.pdf"
    lag_pdf(kildefil, pdf)

    assert ordene(les_cv("cv.pdf", pdf.read_bytes())) == ordene(tekst)


def test_kort_hale_i_to_deler_leses_som_en_kolonne():
    """To referanser side om side nederst er færre enn 5 linjer, så siden er én kolonne."""
    # Avsnittet går forbi 85 % av sidebredden (182–194 mm), så ingen stripe går
    # gjennom det, og halen under er bare 4 linjer.
    avsnitt = [
        "Tredjeårsstudent i logistikk som er interessert i hvordan varer kommer fra fabrikk til kunde,",
        "og som har jobbet på lager ved siden av studiene sine i tre år, mest med plukk og pakk av varer.",
        "Vil jobbe med forsyningskjeder etter bacheloren, gjerne i en større bedrift med eget lager i Molde.",
    ]
    referanser = [
        ("Kari Nordmann, daglig leder", "Per Hansen, lagersjef"),
        ("Fjordlys Telekom AS", "Nordlys Distribusjon AS"),
        ("E-post: kari@example.com", "E-post: per@example.com"),
    ]
    plasser = [(20, 30 + 6 * i, linje) for i, linje in enumerate(avsnitt)]
    plasser.append((20, 60, "REFERANSER"))
    for i, (venstre, hoyre) in enumerate(referanser):
        plasser += [(20, 70 + 6 * i, venstre), (120, 70 + 6 * i, hoyre)]
    forventet = avsnitt + ["REFERANSER"] + [f"{v} {h}" for v, h in referanser]

    assert ordene(les_cv("cv.pdf", pdf_med_tekst(plasser))) == ordene("\n".join(forventet))


def test_to_kolonner_fra_toppen_av_siden_gir_venstre_sa_hoyre():
    """Uten topp over kolonnene leses bare venstre og høyre kolonne."""
    venstre = [
        "Lager og logistikk",
        "Truck og varetelling",
        "Norsk og engelsk",
        "Fotball og friluftsliv",
        "Excel og Word",
        "Plukk og pakk",
    ]
    hoyre = [
        "Lagermedarbeider hos Nordlys Distribusjon",
        "Sesongarbeider hos Romsdal Hagesenter",
        "Bachelor i logistikk ved Høgskolen i Fjordvik",
        "Studiespesialisering ved Kvamsli videregående",
        "Bacheloroppgave om plassering av varer",
        "Trener for et guttelag i fotball",
    ]
    plasser = [(20, 20 + 6 * i, linje) for i, linje in enumerate(venstre)]
    plasser += [(90, 20 + 6 * i, linje) for i, linje in enumerate(hoyre)]

    assert ordene(les_cv("cv.pdf", pdf_med_tekst(plasser))) == ordene(
        "\n".join(venstre + hoyre)
    )


# TXT


def b_tekst() -> str:
    return (EKSEMPLER / "B" / "cv.txt").read_text(encoding="utf-8")


def test_txt_gir_samme_tekst_som_fila():
    innhold = (EKSEMPLER / "B" / "cv.txt").read_bytes()
    assert normaliser(les_cv("cv.txt", innhold)) == normaliser(b_tekst())


@pytest.mark.parametrize(
    "innhold",
    [
        pytest.param(lambda t: b"\xef\xbb\xbf" + t.encode("utf-8"), id="utf-8 med BOM"),
        pytest.param(lambda t: t.encode("cp1252"), id="cp1252"),
    ],
)
def test_txt_med_bom_og_som_cp1252_gir_samme_tekst(innhold):
    assert normaliser(les_cv("cv.txt", innhold(b_tekst()))) == normaliser(b_tekst())


def test_txt_returneres_som_den_er():
    assert les_cv("cv.txt", "  Øl\r\nlinje  \n\n\n".encode("utf-8")) == "  Øl\r\nlinje  \n\n\n"


def test_txt_med_byte_som_ikke_finnes_i_cp1252_gir_tekst():
    assert les_cv("cv.txt", b"Kari \x81 Nordmann") == "Kari � Nordmann"


@pytest.mark.parametrize("innhold", [b"", b"   \r\n  "])
def test_tom_txt_gir_tom_tekst(innhold):
    assert les_cv("cv.txt", innhold) == innhold.decode("ascii")


@pytest.mark.parametrize("filnavn", ["CV.TXT", "cv.Txt"])
def test_endelsen_txt_er_lik_uansett_store_og_sma_bokstaver(filnavn):
    assert les_cv(filnavn, b"Kari") == "Kari"


def test_endelsen_pdf_er_lik_uansett_store_og_sma_bokstaver():
    innhold = (EKSEMPLER / "A" / "cv.pdf").read_bytes()
    assert les_cv("CV.PDF", innhold) == les_eksempel("A")


# Feil type


@pytest.mark.parametrize(
    ("filnavn", "innhold"),
    [
        pytest.param("cv.docx", b"PK\x03\x04", id="docx"),
        pytest.param("cv", b"Kari Nordmann", id="ingen endelse"),
        pytest.param("cv.pdf", b"Kari Nordmann", id="pdf uten %PDF-"),
        pytest.param("cv.pdf", b" %PDF-1.4", id="pdf som ikke starter med %PDF-"),
        pytest.param("cv.txt", b"%PDF-1.4\nKari", id="txt som starter med %PDF-"),
        pytest.param("cv.pdf.exe", b"%PDF-1.4", id="exe"),
        # Issue #91: NUL-byte betyr UTF-16 eller en binær fil, ikke tekst.
        pytest.param("cv.txt", "Kari Nordmann".encode("utf-16-le"), id="txt i utf-16 uten BOM"),
        pytest.param("cv.txt", "Kari Nordmann".encode("utf-16"), id="txt i utf-16 med BOM"),
        pytest.param("cv.txt", b"\xef\xbb\xbfKari\x00Nordmann", id="txt i utf-8 med NUL"),
        pytest.param("cv.txt", b"PK\x03\x04\x14\x00\x00\x00", id="binaer fil som txt"),
        # UTF-16 med bare kyrilliske tegn har ingen NUL-byte, men har BOM.
        pytest.param("cv.txt", "Привет".encode("utf-16"), id="txt i utf-16 med BOM uten NUL"),
        pytest.param("cv.txt", b"\xfe\xff\x04\x1f", id="utf-16 BE BOM"),
        pytest.param("cv.txt", "Kari".encode("utf-32"), id="txt i utf-32 med BOM"),
        pytest.param("cv.txt", b"\x00\x00\xfe\xff", id="utf-32 BE BOM"),
    ],
)
def test_feil_filtype(filnavn, innhold):
    with pytest.raises(FeilFiltype):
        les_cv(filnavn, innhold)


# Størrelse


def test_noyaktig_5_mb_er_lov():
    assert len(les_cv("cv.txt", b"a" * CV_FIL_MAKS_BYTE)) == CV_FIL_MAKS_BYTE


@pytest.mark.parametrize("filnavn", ["cv.txt", "cv.pdf", "cv.docx"])
def test_5_mb_pluss_1_byte_gir_for_stor_fil(filnavn):
    """Størrelsen sjekkes først, så også en fil av feil type gir ForStorFil."""
    with pytest.raises(ForStorFil):
        les_cv(filnavn, b"%PDF-" + b"a" * (CV_FIL_MAKS_BYTE - 4))


# PDF uten tekst og ødelagt PDF


def test_pdf_uten_tekst_gir_tom_pdf():
    with pytest.raises(TomPDF):
        les_cv("cv.pdf", tom_side_pdf())


@pytest.mark.parametrize(
    "innhold",
    [b"%PDF-", b"%PDF-1.4\nKari Nordmann, ikke en ekte PDF", b"%PDF-1.4\n" + b"\x00" * 100],
)
def test_odelagt_pdf_gir_tom_pdf(innhold):
    with pytest.raises(TomPDF) as feil:
        les_cv("cv.pdf", innhold)
    # Ingenting fra fila følger med i unntaket (AD-9)
    assert feil.value.__cause__ is None
    assert feil.value.__context__ is None


# Feiltypene og meldingene


@pytest.mark.parametrize(
    ("feiltype", "melding"),
    [
        (FeilFiltype, meldinger.FIL_FEIL_TYPE),
        (ForStorFil, meldinger.FIL_FOR_STOR),
        (TomPDF, meldinger.PDF_UTEN_TEKST),
    ],
)
def test_feiltypene_arver_fra_innlesingfeil_og_har_meldingen(feiltype, melding):
    feil = feiltype()
    assert isinstance(feil, InnlesingFeil)
    assert feil.melding == melding
    assert str(feil) == melding


def test_meldingene_har_ordlyden_fra_experience_md():
    assert meldinger.FIL_FEIL_TYPE == "Bare PDF og TXT kan lastes opp."
    assert meldinger.FIL_FOR_STOR == "Filen er større enn 5 MB."
    assert meldinger.PDF_UTEN_TEKST == (
        "Vi fant ingen tekst i PDF-en. Er den skannet? Prøv en PDF laget fra et "
        "tekstprogram, eller en TXT-fil."
    )


def test_feilen_har_ikke_med_filnavnet():
    with pytest.raises(FeilFiltype) as feil:
        les_cv("kari_nordmann_cv.docx", b"Kari")
    assert "kari" not in str(feil.value).lower()


def test_pdf_med_flere_sider_gir_teksten_fra_alle(tmp_path):
    pdf = FPDF()
    pdf.add_font("DejaVu", "", Path(settings.BASE_DIR) / "eksport" / "fonter" / "DejaVuSans.ttf")
    pdf.set_font("DejaVu", "", 11)
    for tekst in ["Side én", "Side to"]:
        pdf.add_page()
        pdf.cell(text=tekst)
    pdf.add_page()  # tom side til slutt
    assert ordene(les_cv("cv.pdf", bytes(pdf.output()))) == ["Side", "én", "Side", "to"]


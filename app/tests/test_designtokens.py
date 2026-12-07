"""UX-DR1, AD-15, NFR-2: designtokens fra DESIGN.md, og ingen ressurser fra nettet.

- static/css/tokens.css har hver farge, typografirolle, hjørne og avstand fra
  front matter i DESIGN.md, i rem og uten px, med -dark-varianter som byttes
  inn under prefers-color-scheme: dark.
- Ingen http://, https:// eller // (adresser uten protokoll) i templates/ og
  static/, så ingen skrift, ikoner, skript eller CSS lastes fra nettet.

Front matter leses med enkle regulære uttrykk, fordi PyYAML ikke står i
requirements.txt.
"""

import re

import pytest

from tests.underprosess import APP_DIR

DESIGN_MD = (
    APP_DIR.parent
    / "_bmad-output/planning-artifacts/ux-designs/ux-G48-flaa-kulseng-otterlei-2026-11-12/DESIGN.md"
)
TOKENS_CSS = APP_DIR / "static" / "css" / "tokens.css"

# Navnene i DESIGN.md og CSS-variablene i tokens.css
FARGER = {
    "background": "bakgrunn",
    "surface": "flate",
    "text": "tekst",
    "text-muted": "tekst-dempet",
    "border": "kant",
    "field-border": "feltkant",
    "accent": "aksent",
    "on-accent": "pa-aksent",
    "match": "matcher",
    "match-bg": "matcher-bg",
    "missing": "mangler",
    "missing-bg": "mangler-bg",
    "danger": "fare",
    "on-danger": "pa-fare",
    "info-bg": "info-bg",
}
SKRIFTROLLER = {
    "heading": "overskrift",
    "heading-sm": "overskrift-liten",
    "body": "brodtekst",
    "small": "liten",
    "label": "etikett",
    "tag": "merke",
    "letter": "brev",
}
SKRIFTEGENSKAPER = {
    "fontSize": "storrelse",
    "fontWeight": "vekt",
    "lineHeight": "linjehoyde",
    "letterSpacing": "sperring",
}
HJORNER = {"sm": "liten", "DEFAULT": None, "full": "full"}
AVSTANDER = {
    "content-max": "innhold-maks",
    "gutter-mobile": "marg-mobil",
    "gutter-desktop": "marg-pc",
}


def front_matter() -> dict[str, dict]:
    """Seksjonene colors, typography, rounded og spacing fra DESIGN.md."""
    tekst = DESIGN_MD.read_text(encoding="utf-8").split("---")[1]
    seksjoner: dict[str, dict] = {}
    seksjon = rolle = None
    for linje in tekst.splitlines():
        linje = re.sub(r"\s+#.*$", "", linje) if not linje.lstrip().startswith("#") else ""
        if not linje.strip():
            continue
        if m := re.match(r"^([\w-]+):\s*$", linje):
            seksjon = m.group(1)
            seksjoner[seksjon] = {}
        elif m := re.match(r"^  '?([\w-]+)'?:\s*$", linje):
            rolle = m.group(1)
            seksjoner[seksjon][rolle] = {}
        elif m := re.match(r"^  '?([\w-]+)'?:\s*'?([^']+?)'?\s*$", linje):
            seksjoner[seksjon][m.group(1)] = m.group(2)
        elif m := re.match(r"^    (\w+):\s*'?([^']+?)'?\s*$", linje):
            seksjoner[seksjon][rolle][m.group(1)] = m.group(2)
    return seksjoner


def rem(verdi: str) -> str:
    """«24px» blir «1.5rem» (16 px = 1 rem). Andre verdier står som de er."""
    if m := re.fullmatch(r"(\d+(?:\.\d+)?)px", verdi):
        return f"{float(m.group(1)) / 16:f}".rstrip("0").rstrip(".") + "rem"
    return verdi


def uten_kommentarer(css: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def css_variabler(css: str) -> dict[str, str]:
    """Variablene i den første :root-blokken (lys modus og -dark-variantene)."""
    rot = re.search(r":root\s*\{(.*?)\}", uten_kommentarer(css), flags=re.S).group(1)
    return {navn: " ".join(verdi.split()) for navn, verdi in re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", rot)}


@pytest.fixture(scope="module")
def design():
    return front_matter()


@pytest.fixture(scope="module")
def tokens():
    return TOKENS_CSS.read_text(encoding="utf-8")


def forventede_tokens(design) -> dict[str, str]:
    forventet = {}
    for navn, verdi in design["colors"].items():
        if navn.endswith("-dark"):
            forventet[f"--farge-{FARGER[navn.removesuffix('-dark')]}-dark"] = verdi.upper()
        else:
            forventet[f"--farge-{FARGER[navn]}"] = verdi.upper()
    for rolle, egenskaper in design["typography"].items():
        for egenskap, verdi in egenskaper.items():
            forventet[f"--skrift-{SKRIFTROLLER[rolle]}-{SKRIFTEGENSKAPER[egenskap]}"] = rem(verdi)
    for navn, verdi in design["rounded"].items():
        forventet["--hjorne" + (f"-{HJORNER[navn]}" if HJORNER[navn] else "")] = rem(verdi)
    for navn, verdi in design["spacing"].items():
        forventet[f"--avstand-{AVSTANDER.get(navn, navn)}"] = rem(verdi)
    return forventet


def test_front_matter_leses_riktig(design):
    # Vakt mot at lesingen av DESIGN.md slutter å virke stille.
    assert len(design["colors"]) == 30
    assert design["colors"]["danger"] == "#B3261E"
    assert design["typography"]["heading"]["fontSize"] == "24px"
    assert design["typography"]["heading"]["letterSpacing"] == "-0.01em"
    assert design["rounded"]["DEFAULT"] == "10px"
    assert design["spacing"]["content-max"] == "720px"
    assert len(design["spacing"]) == 10


def test_tokens_har_hver_verdi_fra_design_md(design, tokens):
    variabler = {
        navn: verdi.upper() if navn.startswith("--farge-") else verdi
        for navn, verdi in css_variabler(tokens).items()
    }
    forventet = forventede_tokens(design)
    mangler_eller_feil = {
        navn: (verdi, variabler.get(navn))
        for navn, verdi in forventet.items()
        if variabler.get(navn) != verdi
    }
    assert mangler_eller_feil == {}


def test_morke_varianter_byttes_inn_under_prefers_color_scheme(tokens):
    css = uten_kommentarer(tokens)
    blokk = re.search(
        r"@media\s*\(prefers-color-scheme:\s*dark\)\s*\{\s*:root\s*\{(.*?)\}", css, flags=re.S
    )
    assert blokk, "Mangler @media (prefers-color-scheme: dark) med :root"
    byttet = dict(re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", blokk.group(1)))
    assert byttet == {
        f"--farge-{navn}": f"var(--farge-{navn}-dark)" for navn in FARGER.values()
    }


def test_systemskrift_og_ingen_px(tokens):
    css = uten_kommentarer(tokens)
    assert "px" not in css
    assert "@font-face" not in css
    assert css_variabler(tokens)["--skrift-familie"] == (
        '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif'
    )


NETTADRESSE = re.compile(r"https?://|//[\w.-]")


TEKSTFILER = {".html", ".css", ".js", ".txt", ".svg"}


def filer_i(*mapper: str):
    """Tekstfilene i mappene. Binære filer (fonter, bilder) hoppes over."""
    for mappe in mapper:
        for sti in sorted((APP_DIR / mappe).rglob("*")):
            if sti.is_file() and sti.suffix.lower() in TEKSTFILER:
                yield sti


def test_ingen_ressurser_fra_nettet():
    filer = list(filer_i("templates", "static"))
    assert any(sti.name == "base.html" for sti in filer)
    assert any(sti.name == "skjema.js" for sti in filer)
    treff = {
        str(sti.relative_to(APP_DIR)): linje.strip()
        for sti in filer
        for linje in sti.read_text(encoding="utf-8").splitlines()
        if NETTADRESSE.search(linje)
    }
    assert treff == {}

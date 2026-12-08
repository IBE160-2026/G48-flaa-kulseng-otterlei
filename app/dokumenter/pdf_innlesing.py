"""Leser CV-teksten fra en PDF- eller TXT-fil (FR-1, NFR-2, SM-2, AD-13).

`les_cv(filnavn, innhold)` er det eneste stedet som leser CV-filer og sjekker
type og størrelse (AD-13). Rekkefølgen er:

1. Størrelsen: over `CV_FIL_MAKS_BYTE` gir `ForStorFil`. Nøyaktig 5 MB er lov.
2. Typen: endelsen (`.pdf` eller `.txt`, uansett store og små bokstaver)
   avgjør typen. En PDF må starte med `%PDF-`, og en TXT får ikke gjøre det.
   En TXT med NUL-byte (UTF-16, eller en binær fil med endelsen `.txt`) eller
   med BOM for UTF-16 eller UTF-32 avvises også (issue #91). Alt annet gir
   `FeilFiltype`.
3. Teksten: TXT leses som UTF-8 med eller uten BOM, ellers cp1252, og
   returneres som den er. En PDF uten tekst, eller som `pdfplumber` ikke kan
   åpne, gir `TomPDF`.

Normalisering skjer hos den som sammenligner (`kjerne.tekst.normaliser`).

To kolonner: `pdfplumber` blander kolonnene i CV C med vanlig
`extract_text()`. Derfor leses hver side slik (Design Notes i spec-en for
story 2.1):

- Ordene deles i linjer etter `top`.
- Nedenfra og opp holdes snittet av de ledige x-intervallene mellom 15 % og
  85 % av sidebredden. Søket stopper ved første linje som gjør at ingen ledig
  stripe er minst 12 pt bred. Linjene under er kolonnene, og det over er
  toppen.
- Stripen godtas bare når kolonnene har minst 5 linjer, og venstre side har
  minst to linjer med tre eller flere ord som har bokstaver og ingen sifre.
  Årstall, tankestreker og kulepunkt teller altså ikke. Ellers blir en CV med
  datokolonne (dato til venstre, tekst til høyre) delt feil, også med
  «2024 – 2027».
- Med stripe leses toppen, venstre og høyre kolonne hver for seg med
  `page.crop()`. Uten stripe leses siden som én kolonne.

Feilene har ikke med filnavn eller innhold, fordi dokumentinnhold aldri skal
havne i unntak eller logger (AD-9).

`dokumenter` importerer aldri `ki` eller `analyse` (AD-2).
"""

import io
from dataclasses import dataclass
from pathlib import Path

import pdfplumber

from kjerne import meldinger
from kjerne.grenser import CV_FIL_MAKS_BYTE

PDF_START = b"%PDF-"
# En tekstfil i UTF-8 eller cp1252 har aldri NUL-byte. UTF-16 og binære filer
# har det nesten alltid (#91). UTF-16 med bare ikke-latinske tegn har ingen
# NUL-byte, men starter med BOM. b"\xff\xfe" dekker også UTF-32 LE.
NUL = b"\x00"
UTF16_32_BOM = (b"\xff\xfe", b"\xfe\xff", b"\x00\x00\xfe\xff")

# Kolonnestripen (AD-13, Design Notes i spec-en for story 2.1)
STRIPE_FRA = 0.15  # andel av sidebredden
STRIPE_TIL = 0.85
STRIPE_MIN_BREDDE = 12  # pt
KOLONNE_MIN_LINJER = 5
VENSTRE_MIN_LANGE_LINJER = 2
LANG_LINJE_MIN_ORD = 3
LINJE_TOLERANSE = 3  # pt mellom `top` for ord på samme linje


class InnlesingFeil(Exception):
    """CV-fila kunne ikke leses. `melding` er teksten fra `kjerne/meldinger.py`."""

    melding = ""

    def __init__(self) -> None:
        super().__init__(self.melding)


class FeilFiltype(InnlesingFeil):
    """Fila er ikke en PDF eller TXT, eller innholdet passer ikke til endelsen."""

    melding = meldinger.FIL_FEIL_TYPE


class ForStorFil(InnlesingFeil):
    """Fila er større enn `CV_FIL_MAKS_BYTE`."""

    melding = meldinger.FIL_FOR_STOR


class TomPDF(InnlesingFeil):
    """PDF-en har ingen tekst, eller `pdfplumber` kan ikke åpne den."""

    melding = meldinger.PDF_UTEN_TEKST


def les_cv(filnavn: str, innhold: bytes) -> str:
    """CV-teksten i fila. Kaster `FeilFiltype`, `ForStorFil` eller `TomPDF` (FR-1, AD-13)."""
    if len(innhold) > CV_FIL_MAKS_BYTE:
        raise ForStorFil()

    endelse = Path(filnavn).suffix.lower()
    er_pdf = innhold.startswith(PDF_START)
    if endelse == ".pdf" and er_pdf:
        return _les_pdf(innhold)
    if endelse == ".txt" and not er_pdf and _er_utf8_eller_cp1252(innhold):
        return _les_txt(innhold)
    raise FeilFiltype()


def _er_utf8_eller_cp1252(innhold: bytes) -> bool:
    """Usann for UTF-16, UTF-32 og binære filer (#91)."""
    return NUL not in innhold and not innhold.startswith(UTF16_32_BOM)


def _les_txt(innhold: bytes) -> str:
    """UTF-8 med eller uten BOM, ellers cp1252. Teksten endres ikke ellers."""
    try:
        return innhold.decode("utf-8-sig")
    except UnicodeDecodeError:
        # Fem byte er udefinert i cp1252. De blir � i stedet for en feil.
        return innhold.decode("cp1252", errors="replace")


def _les_pdf(innhold: bytes) -> str:
    sider = None
    try:
        with pdfplumber.open(io.BytesIO(innhold)) as pdf:
            sider = [_les_side(side) for side in pdf.pages]
    except Exception:
        # Ødelagt eller kryptert PDF. Feilen kastes utenfor `except`, så det
        # opprinnelige unntaket ikke følger med i `__context__` (AD-9).
        pass
    if sider is None:
        raise TomPDF()

    tekst = "\n".join(side for side in sider if side.strip())
    if not tekst.strip():
        raise TomPDF()
    return tekst


@dataclass
class _Linje:
    top: float
    bottom: float
    ord: list[dict]


def _linjer(ord: list[dict]) -> list[_Linje]:
    """Ordene gruppert i linjer etter `top`, ovenfra og ned."""
    linjer: list[_Linje] = []
    for o in sorted(ord, key=lambda o: (o["top"], o["x0"])):
        if linjer and o["top"] - linjer[-1].top <= LINJE_TOLERANSE:
            linje = linjer[-1]
            linje.ord.append(o)
            linje.bottom = max(linje.bottom, o["bottom"])
        else:
            linjer.append(_Linje(top=o["top"], bottom=o["bottom"], ord=[o]))
    return linjer


def _snitt(ledige: list[tuple[float, float]], linje: _Linje) -> list[tuple[float, float]]:
    """De ledige intervallene minus x-utstrekningen til hvert ord i linjen."""
    for o in linje.ord:
        ledige = [
            del_
            for fra, til in ledige
            for del_ in ((fra, min(til, o["x0"])), (max(fra, o["x1"]), til))
            if del_[1] > del_[0]
        ]
    return ledige


def _er_ord(tekst: str) -> bool:
    """Et ord med bokstaver og uten sifre. «2024», «–» og «•» er ikke ord her."""
    return any(c.isalpha() for c in tekst) and not any(c.isdigit() for c in tekst)


def _bredeste(ledige: list[tuple[float, float]]) -> tuple[float, float] | None:
    brede = [del_ for del_ in ledige if del_[1] - del_[0] >= STRIPE_MIN_BREDDE]
    return max(brede, key=lambda del_: del_[1] - del_[0], default=None)


def _finn_kolonner(linjer: list[_Linje], x0: float, bredde: float) -> tuple[int, float] | None:
    """(første kolonnelinje, x midt i stripen), eller `None` for én kolonne."""
    ledige = [(x0 + bredde * STRIPE_FRA, x0 + bredde * STRIPE_TIL)]
    stripe = None
    forste = len(linjer)
    for i in range(len(linjer) - 1, -1, -1):
        neste = _snitt(ledige, linjer[i])
        neste_stripe = _bredeste(neste)
        if neste_stripe is None:
            break
        ledige, stripe, forste = neste, neste_stripe, i

    if stripe is None:
        return None
    kolonnelinjer = linjer[forste:]
    if len(kolonnelinjer) < KOLONNE_MIN_LINJER:
        return None
    midt = (stripe[0] + stripe[1]) / 2
    lange_til_venstre = sum(
        1
        for linje in kolonnelinjer
        if sum(1 for o in linje.ord if o["x1"] <= midt and _er_ord(o["text"]))
        >= LANG_LINJE_MIN_ORD
    )
    if lange_til_venstre < VENSTRE_MIN_LANGE_LINJER:
        return None
    return forste, midt


def _tekst(side) -> str:
    return side.extract_text() or ""


def _les_side(side) -> str:
    """Teksten på én side: toppen, så venstre kolonne, så høyre, eller hele siden."""
    linjer = _linjer(side.extract_words())
    kolonner = _finn_kolonner(linjer, side.bbox[0], side.width)
    if kolonner is None:
        return _tekst(side)

    # Ordene og `crop()` bruker samme koordinater, med `top` målt ovenfra.
    forste, midt = kolonner
    x0, y0, x1, y1 = side.bbox
    skille = (linjer[forste - 1].bottom + linjer[forste].top) / 2 if forste > 0 else y0
    deler = [
        side.crop((x0, y0, x1, skille)) if skille > y0 else None,
        side.crop((x0, skille, midt, y1)),
        side.crop((midt, skille, x1, y1)),
    ]
    return "\n".join(t for del_ in deler if del_ is not None and (t := _tekst(del_)))

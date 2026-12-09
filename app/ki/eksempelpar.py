"""Eksempelparene i testmodus: hash og filnavn for de lagrede svarene (FR-9 – FR-11, AD-6).

Dette er det eneste stedet som vet hvordan eksempelparene ser ut (AD-6).
`TestmodusKlient`, eksempelknappen (story 2.4) og `lag_lagrede_svar`
(story 4.5) bruker funksjonene her.

- `eksempel_hash(cv_tekst, annonse)` er sha256 av de to tekstene etter
  `kjerne.tekst.normaliser()`, med `"\\n\\x1e\\n"` mellom.
- `svarfil(par, operasjon, **innstillinger)` gir stien til den lagrede
  svarfila, for eksempel `testdata/eksempler/A/svar/gap_analyse__en.json`.
- `finn_par(cv_tekst, annonse)` gir paret (A, B eller C) tekstene hører til,
  eller `None`.
- `finn_eksempelpar(cv_tekst)` gir paret (A, B eller C) CV-teksten alene
  hører til, eller `None`. Steg 2 bruker den til å fylle inn annonsen til
  paret (story 3.2). Par D har samme CV som A, så CV-en til D gir «A».
- `hent_eksempelpar(par)` gir CV-fila, annonsen og `Fasit` for A, B, C og D.
  Fasiten leses bare herfra (AD-17).
- `kildetekst(par)` gir CV-teksten fra `cv_kilde.txt` eller `cv.txt`, uten
  kolonnemerkene. `lag_lagrede_svar` bruker den til kommandoen byttes til
  `les_cv` (se deferred-work).

Referanseteksten til et par er `les_cv()` (AD-13) på parets CV-fil og
`annonse.txt`. Hashene regnes ut første gang de trengs, huskes med
`functools.cache` og lagres ikke på disk, så `migrate` og testene ikke leser
PDF-ene ved oppstart. Eksemplene ligger i `settings.EKSEMPLER_DIR`.

`hent_eksempelpar` og `Fasit` skulle etter epics.md komme i story 2.1. De ble
laget i story 4.5, fordi evalueringsrapporten trenger fasiten (Ole 2026-12-07).
"""

import functools
import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
from typing import get_args

from django.conf import settings
from pydantic import BaseModel, ConfigDict

from ki.modeller import SprakKode, SvarformKode, ToneKode
from kjerne.tekst import normaliser

# Par D har samme CV som A og brukes bare i evalueringen (AD-6).
PAR_I_TESTMODUS = ("A", "B", "C")
ALLE_PAR = ("A", "B", "C", "D")

OPERASJONER = ("gap_analyse", "brev", "cv_forbedring", "nokkelord_forklaring")

SKILLE = "\n\x1e\n"


def eksempel_hash(cv_tekst: str, annonse: str) -> str:
    """Hashen som avgjør om en CV og en annonse er et eksempelpar (AD-6)."""
    tekst = normaliser(cv_tekst) + SKILLE + normaliser(annonse)
    return hashlib.sha256(tekst.encode("utf-8")).hexdigest()


def svarfil(par: str, operasjon: str, **innstillinger: str) -> Path:
    """Stien til den lagrede svarfila for et par og en operasjon (AD-6).

    Filnavnet er `<operasjon>__<sprak>.json`, og for brev
    `brev__<sprak>__<tone>__<svarform>.json`. Andre innstillinger enn disse
    gir `ValueError`, så klienten og `lag_lagrede_svar` ikke kan lage ulike
    filnavn.
    """
    if operasjon not in OPERASJONER:
        raise ValueError(f"Ukjent operasjon: {operasjon!r}")
    if operasjon == "brev":
        forventet = {"sprak": SprakKode, "tone": ToneKode, "svarform": SvarformKode}
    else:
        forventet = {"sprak": SprakKode}
    if set(innstillinger) != set(forventet):
        raise ValueError(
            f"{operasjon} trenger innstillingene {sorted(forventet)}, fikk {sorted(innstillinger)}"
        )
    for navn, lovlige in forventet.items():
        if innstillinger[navn] not in get_args(lovlige):
            raise ValueError(f"Ugyldig {navn}: {innstillinger[navn]!r}")

    filnavn = "__".join([operasjon, *(innstillinger[navn] for navn in forventet)]) + ".json"
    return Path(settings.EKSEMPLER_DIR) / par / "svar" / filnavn


def _les_cv(filnavn: str, innhold: bytes) -> str:
    """Leser CV-fila med `dokumenter.pdf_innlesing.les_cv` (AD-2, AD-13).

    Importen skjer her og ikke øverst, fordi `les_cv` kommer i story 2.1
    (PR #92), som kan bli flettet etter denne. Til den er flettet, virker
    testmodus bare i testene, som bytter ut denne funksjonen.
    """
    from dokumenter.pdf_innlesing import les_cv

    return les_cv(filnavn, innhold)


def _cv_fil(par: str) -> Path:
    """CV-fila til paret: `cv.pdf` for A og C, `cv.txt` for B."""
    mappe = Path(settings.EKSEMPLER_DIR) / par
    pdf = mappe / "cv.pdf"
    return pdf if pdf.exists() else mappe / "cv.txt"


def _referansetekst(par: str) -> tuple[str, str]:
    """CV-teksten fra `les_cv()` og annonsen til paret (AD-6)."""
    cv_fil = _cv_fil(par)
    cv_tekst = _les_cv(cv_fil.name, cv_fil.read_bytes())
    annonse = (Path(settings.EKSEMPLER_DIR) / par / "annonse.txt").read_text(encoding="utf-8")
    return cv_tekst, annonse


@functools.cache
def _par_hasher() -> dict[str, str]:
    """Hash -> par for A, B og C. Regnes ut én gang, første gang den trengs (AD-6)."""
    return {eksempel_hash(*_referansetekst(par)): par for par in PAR_I_TESTMODUS}


def finn_par(cv_tekst: str, annonse: str) -> str | None:
    """Paret CV-en og annonsen hører til, eller `None` (FR-10, FR-11)."""
    return _par_hasher().get(eksempel_hash(cv_tekst, annonse))


@functools.cache
def _par_cv_tekster() -> dict[str, str]:
    """`normaliser()` av referanseteksten til CV-en -> par for A, B og C (AD-6)."""
    tekster = {}
    for par in PAR_I_TESTMODUS:
        cv_fil = _cv_fil(par)
        tekster[normaliser(_les_cv(cv_fil.name, cv_fil.read_bytes()))] = par
    return tekster


def finn_eksempelpar(cv_tekst: str) -> str | None:
    """Paret (A, B eller C) CV-teksten er referanseteksten til, eller `None` (AD-6).

    Teksten sammenlignes etter `normaliser()`, så linjeskift og mellomrom på
    slutten av linjene ikke spiller noen rolle. D er aldri med (AD-6).
    """
    return _par_cv_tekster().get(normaliser(cv_tekst))


# Fasiten (AD-17). Formatet er bestemt av fasit.json i testdata/eksempler/.
# Ukjente felt gir feil, så en endret fasit ikke blir lest feil i det stille.


class _Streng(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class FasitKrav(_Streng):
    """Et krav i fasiten. `alias` er andre ord for kravet, også på andre språk."""

    krav: str
    alias: list[str] = []
    merknad: str | None = None


class FasitNokkelord(_Streng):
    i_annonsen: list[str]
    funnet: list[str]
    mangler: list[str]
    andel: float


class FasitFloskler(_Streng):
    nb: list[str]
    en: list[str]


class FasitSprakOgTone(_Streng):
    alle: list[str]
    nb: list[str]
    en: list[str]
    formell: list[str]
    uformell: list[str]
    fullt_utkast: list[str]
    kun_forslag: list[str]


class Fasit(_Streng):
    """Fasiten for et eksempelpar (AD-17)."""

    par: str
    fakta_i_cv: list[str]
    krav_matcher: list[FasitKrav]
    krav_mangler: list[FasitKrav]
    nokkelord: FasitNokkelord
    floskler: FasitFloskler
    sprak_og_tone: FasitSprakOgTone


@dataclass(frozen=True)
class Eksempelpar:
    """CV-fila, annonsen og fasiten for et par (AD-6)."""

    par: str
    cv_fil: Path
    annonse: str
    fasit: Fasit


def hent_eksempelpar(par: str) -> Eksempelpar:
    """CV-fila, annonsen og fasiten for A, B, C eller D (AD-6, AD-17)."""
    if par not in ALLE_PAR:
        raise ValueError(f"Ukjent eksempelpar: {par!r}")
    mappe = Path(settings.EKSEMPLER_DIR) / par
    return Eksempelpar(
        par=par,
        cv_fil=_cv_fil(par),
        annonse=(mappe / "annonse.txt").read_text(encoding="utf-8"),
        fasit=Fasit.model_validate_json((mappe / "fasit.json").read_text(encoding="utf-8")),
    )


_KOLONNEMERKE = re.compile(r"^\[(?:VENSTRE|HØYRE)\][ \t]*$", flags=re.MULTILINE)


def kildetekst(par: str) -> tuple[str, str]:
    """CV-teksten fra kildefila til paret, og navnet på fila.

    For A, C og D er det `cv_kilde.txt`, som PDF-en er laget fra, og for B
    `cv.txt`. Linjene `[VENSTRE]` og `[HØYRE]` blir tomme linjer, så kolonnene
    står som egne avsnitt. Story 2.1 krever at
    `les_cv` gir ordene i samme rekkefølge, så Claude får den samme teksten som
    appen vil sende. `lag_lagrede_svar` bruker denne til kommandoen byttes til
    `les_cv` (se deferred-work, Ole 2026-12-07).
    """
    mappe = Path(settings.EKSEMPLER_DIR) / par
    fil = mappe / "cv_kilde.txt"
    if not fil.exists():
        fil = mappe / "cv.txt"
    return _KOLONNEMERKE.sub("", fil.read_text(encoding="utf-8")), fil.name

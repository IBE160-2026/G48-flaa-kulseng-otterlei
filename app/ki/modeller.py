"""Typene som går inn og ut av KI-laget (FR-5 – FR-8, FR-18, FR-21, AD-3, AD-4).

Pydantic-modellene er formatet Claude svarer i (`messages.parse`, AD-4), og
formatet de lagrede svarene i testmodus har (AD-6). Feltnavnene er de
promptene i `ki/prompter/` forutsetter (se tabellen i `ki/prompter/README.md`).
Verdiene i `Innstillinger` er de samme som i `kjerne/valg.py` (AD-16).
"""

from typing import Literal

from pydantic import BaseModel

SprakKode = Literal["nb", "en"]
ToneKode = Literal["formell", "uformell"]
SvarformKode = Literal["fullt_utkast", "kun_forslag"]


class Innstillinger(BaseModel):
    """Valgene brukeren gjør for brevet (FR-4, AD-3)."""

    sprak: SprakKode
    tone: ToneKode
    svarform: SvarformKode
    onskede_nokkelord: list[str]


class Krav(BaseModel):
    """Ett krav fra annonsen og om CV-en dekker det (FR-5)."""

    krav: str
    status: Literal["matcher", "mangler"]
    begrunnelse: str


class GapAnalyse(BaseModel):
    """Gap-analysen: kravene i annonsen sammenlignet med CV-en (FR-5)."""

    krav: list[Krav]


class Brev(BaseModel):
    """Søknadsbrevet som avsnitt (fullt utkast) eller punkter (kun forslag) (FR-6, AD-8).

    Story 5.1 legger til `svarform` og sjekken av at akkurat ett av feltene er tomt.
    """

    avsnitt: list[str]
    punkter: list[str]


class CVForslag(BaseModel):
    """Ett forslag til en del av CV-en (FR-18)."""

    del_av_cv: str
    forslag: str


class CVForbedringer(BaseModel):
    """Forslagene til forbedringer av CV-en (FR-18)."""

    forslag: list[CVForslag]


class Omformulering(BaseModel):
    """Et forslag til hvordan et nøkkelord kan komme fram i CV-en (FR-21)."""

    nokkelord: str
    forslag: str


class Forklaring(BaseModel):
    """KI-forklaringen av nøkkelordresultatet (FR-21)."""

    forklaring: str
    omformuleringer: list[Omformulering]

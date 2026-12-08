"""Typene som går inn og ut av KI-laget (FR-5 – FR-8, FR-18, FR-21, AD-3, AD-4).

Pydantic-modellene er formatet Claude svarer i (`messages.parse`, AD-4), og
formatet de lagrede svarene i testmodus har (AD-6). Feltnavnene er de
promptene i `ki/prompter/` forutsetter (se tabellen i `ki/prompter/README.md`).
Verdiene i `Innstillinger` er de samme som i `kjerne/valg.py` (AD-16).
"""

from typing import Literal, Self

from pydantic import BaseModel, model_validator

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


class BrevTekst(BaseModel):
    """Skjemaet Claude svarer i for brevet (FR-6, FR-7, AD-4).

    Det har ikke `svarform`, så modellen ikke kan velge en annen svarform enn
    brukeren. `ClaudeKlient` lager `Brev` av svaret med svarformen fra
    `Innstillinger`.
    """

    avsnitt: list[str]
    punkter: list[str]


class Brev(BaseModel):
    """Søknadsbrevet som avsnitt (fullt utkast) eller punkter (kun forslag) (FR-6, FR-7, AD-8).

    `svarform` settes av koden ut fra `Innstillinger`, ikke av KI. Akkurat ett
    av `avsnitt` og `punkter` er tomt: `fullt_utkast` har avsnitt og ingen
    punkter, `kun_forslag` har punkter og ingen avsnitt. Visning og eksport
    leser alltid `svarform`. Et avsnitt eller punkt kan ikke være tomt eller
    bare mellomrom (issue #108).

    `analyse/` importerer typen gjennom modulen (`from ki import modeller as
    ki_modeller`, så `ki_modeller.Brev`), så den ikke forveksles med
    Django-modellen `analyse.models.Brev`.
    """

    svarform: SvarformKode
    avsnitt: list[str]
    punkter: list[str]

    @model_validator(mode="after")
    def _ett_felt_etter_svarformen(self) -> Self:
        if any(not tekst.strip() for tekst in self.avsnitt + self.punkter):
            raise ValueError("Avsnitt og punkter kan ikke være tomme eller bare mellomrom.")
        if self.svarform == "fullt_utkast":
            if not self.avsnitt or self.punkter:
                raise ValueError("Et fullt utkast skal ha avsnitt og ingen punkter.")
        elif not self.punkter or self.avsnitt:
            raise ValueError("Kun forslag skal ha punkter og ingen avsnitt.")
        return self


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

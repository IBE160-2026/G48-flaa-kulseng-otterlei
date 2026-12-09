"""Fremdriftslinjen i veiviseren (UX-DR7, AD-22).

De fire stegene har navn, kortnavn (vises under 600 px) og stien fra AD-22.
`lag_fremdrift` gir status for hvert steg ut fra steget brukeren står i og det
siste steget brukeren kan nå. Det siste steget regnes ut av
`analyse.tjenester.siste_steg(bruker)` (AD-22), ikke her.

Et steg er en lenke («fullført») når nummeret er høyst siste steg og det ikke
er det aktive steget. Resten er låst (Henriks beslutning etter gjennomgang 1
av story 0.3). Siste steg kan ikke være mindre enn det aktive steget.
"""

from dataclasses import dataclass

from django.urls import reverse_lazy
from django.utils.functional import Promise

FULLFORT = "fullfort"
AKTIVT = "aktivt"
LAST = "last"


@dataclass(frozen=True)
class Steg:
    nr: int
    navn: str
    kortnavn: str
    sti: str | Promise  # steg 1 og 2 er reverse_lazy()


@dataclass(frozen=True)
class Fremdriftssteg:
    nr: int
    navn: str
    kortnavn: str
    sti: str | Promise  # steg 1 og 2 er reverse_lazy()
    status: str


# Steg 1 og 2 bruker URL-navnene fra story 2.2 og 3.2. Steg 3 og 4 har faste
# stier til viewene finnes (Epic 3–5, #63 B11, deferred-work.md).
STEG = (
    Steg(1, "CV", "CV", reverse_lazy("dokumenter:cv")),
    Steg(2, "Annonse og valg", "Annonse", reverse_lazy("analyse:annonse")),
    Steg(3, "Analyse", "Analyse", "/resultat/"),
    Steg(4, "Søknad", "Søknad", "/resultat/brev/"),
)


def lag_fremdrift(aktivt_steg: int, siste_steg: int) -> list[Fremdriftssteg]:
    """Stegene med status `fullfort`, `aktivt` eller `last`."""
    for verdi in (aktivt_steg, siste_steg):
        if not 1 <= verdi <= len(STEG):
            raise ValueError(f"Steget må være mellom 1 og {len(STEG)}, ikke {verdi!r}.")
    if siste_steg < aktivt_steg:
        raise ValueError(
            f"Siste steg ({siste_steg}) kan ikke være mindre enn det aktive steget ({aktivt_steg})."
        )

    def status(nr: int) -> str:
        if nr == aktivt_steg:
            return AKTIVT
        if nr <= siste_steg:
            return FULLFORT
        return LAST

    return [
        Fremdriftssteg(s.nr, s.navn, s.kortnavn, s.sti, status(s.nr)) for s in STEG
    ]

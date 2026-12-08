"""Tjenestene for CV-en (FR-1, FR-2, FR-14, FR-15, AD-2, AD-8, AD-9, AD-20).

Bare `dokumenter` skriver til og sletter `CV`, og bare gjennom denne modulen
(AD-2, AD-8).

- `lagre_cv(bruker, filnavn, innhold)`: eneste sted som lagrer en opplastet
  CV (story 2.2). Teksten leses med `les_cv`, og `InnlesingFeil` blir
  `BrukerFeil` med samme melding, uten det opprinnelige unntaket (AD-9,
  AD-20). Teksten lagres uten mellomrom først og sist (`strip()`). Tom
  tekst eller over `CV_TEKST_MAKS` tegn gir `BrukerFeil`, og ingenting
  lagres. Ellers slettes den gamle raden, og
  med den `Analyse` og resten av kjeden, og en ny lages i samme transaksjon
  (AD-8). Slettingen leser ikke de krypterte feltene (`.only("pk")`), så den
  virker også når de gamle dataene ikke kan dekrypteres.
- `hent_cv(bruker)`: CV-en til brukeren, eller `None`. Views henter alltid
  med `request.user` (AD-10).

Feilene har aldri med filnavn eller innhold (AD-9). `dokumenter` importerer
aldri `ki` eller `analyse` (AD-2).
"""

from django.db import transaction

from dokumenter.models import CV
from dokumenter.pdf_innlesing import InnlesingFeil, les_cv
from kjerne import meldinger
from kjerne.feil import BrukerFeil
from kjerne.grenser import CV_TEKST_MAKS


def lagre_cv(bruker, filnavn: str, innhold: bytes) -> CV:
    """Leser og lagrer CV-en kryptert. Erstatter den forrige (FR-1, AD-8)."""
    try:
        tekst = les_cv(filnavn, innhold)
    except InnlesingFeil as feil:
        raise BrukerFeil(feil.melding) from None

    # Samme verdi sjekkes og lagres, så mellomrom først og sist ikke kan
    # gjøre den lagrede teksten lengre enn grensen.
    tekst = tekst.strip()
    if not tekst:
        raise BrukerFeil(meldinger.CV_TEKST_TOM)
    if len(tekst) > CV_TEKST_MAKS:
        raise BrukerFeil(meldinger.CV_TEKST_FOR_LANG)

    with transaction.atomic():
        CV.objects.filter(bruker=bruker).only("pk").delete()
        return CV.objects.create(bruker=bruker, filnavn=filnavn, fil=innhold, tekst=tekst)


def hent_cv(bruker) -> CV | None:
    """CV-en til brukeren, eller `None` når brukeren ikke har lastet opp noen."""
    return CV.objects.filter(bruker=bruker).first()

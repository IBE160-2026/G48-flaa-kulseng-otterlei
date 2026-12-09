"""Tjenestene for CV-en (FR-1, FR-2, FR-14, FR-15, FR-16, AD-2, AD-8, AD-9, AD-20).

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
- `lagre_cv_tekst(bruker, tekst)`: eneste sted som lagrer rettet CV-tekst
  (story 2.3, FR-2). Linjeskift gjøres om til LF, og mellomrom først og
  sist fjernes. Tom tekst eller over `CV_TEKST_MAKS` tegn gir `BrukerFeil`,
  og ingenting lagres. Er teksten lik den lagrede etter
  `kjerne.tekst.normaliser()`, endres ingenting. Ellers slettes `Analyse`
  (og med den `Brev` og `CVForbedring`), og teksten lagres i samme
  transaksjon (AD-8).
- `har_analyse(cv)`: sann når CV-en har en `Analyse`. Brukes til varselet
  «Dette erstatter analysen og utkastet du har nå.» i steg 1 (UX-DR11).
- `hent_cv(bruker)`: CV-en til brukeren, eller `None`. Views henter alltid
  med `request.user` (AD-10).
- `slett_cv(bruker)`: eneste sted som sletter dokumentene til brukeren
  (story 2.5, FR-16). CV-raden slettes med `.only("pk")`, og `CASCADE`
  tar `Analyse`, `Brev` og `CVForbedring` (AD-8). De krypterte feltene
  leses aldri, så slettingen virker også når dataene ikke kan dekrypteres
  (AD-9). Uten CV skjer ingenting, så en ny sletting gir ingen feil.
  Kontoen beholdes.

`dokumenter` ser analysen bare gjennom den omvendte relasjonen `cv.analyse`
(`CV.analyse.related.related_model`) og leser aldri de krypterte feltene i
den (`.only("pk")`, `exists()`). Feilene har aldri med filnavn eller innhold
(AD-9). `dokumenter` importerer aldri `ki` eller `analyse` (AD-2, AD-22).
"""

from django.db import transaction

from dokumenter.models import CV
from dokumenter.pdf_innlesing import InnlesingFeil, les_cv
from kjerne import meldinger
from kjerne.feil import BrukerFeil
from kjerne.grenser import CV_TEKST_MAKS
from kjerne.tekst import normaliser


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


def _analyser(cv: CV):
    """Analysen til CV-en som queryset, uten å importere `analyse` (AD-2)."""
    return CV.analyse.related.related_model.objects.filter(cv=cv)


def har_analyse(cv: CV) -> bool:
    """Sann når CV-en har en `Analyse` (UX-DR11). Leser ingen krypterte felt."""
    return _analyser(cv).exists()


def lagre_cv_tekst(bruker, tekst: str) -> CV:
    """Lagrer CV-teksten brukeren har rettet (FR-2, AD-8).

    Brukeren må ha en CV (`CV.DoesNotExist` ellers). Viewet sjekker det først.
    Lesingen, sammenligningen og skrivingen skjer i én transaksjon, så en
    samtidig `lagre_cv` ikke kan komme imellom (SQLite med IMMEDIATE).
    """
    ny = tekst.replace("\r\n", "\n").replace("\r", "\n").strip()
    if not ny:
        raise BrukerFeil(meldinger.CV_TEKST_TOM_RETTET)
    if len(ny) > CV_TEKST_MAKS:
        raise BrukerFeil(meldinger.CV_TEKST_FOR_LANG)

    with transaction.atomic():
        cv = CV.objects.get(bruker=bruker)
        # Uendret tekst skal ikke slette analysen (AD-8).
        if normaliser(ny) == normaliser(cv.tekst):
            return cv
        _analyser(cv).only("pk").delete()
        cv.tekst = ny
        cv.save(update_fields=["tekst"])
    return cv


def hent_cv(bruker) -> CV | None:
    """CV-en til brukeren, eller `None` når brukeren ikke har lastet opp noen."""
    return CV.objects.filter(bruker=bruker).first()


def slett_cv(bruker) -> None:
    """Sletter CV-en og alt som bygger på den. Kontoen beholdes (FR-16, AD-8, AD-9)."""
    CV.objects.filter(bruker=bruker).only("pk").delete()

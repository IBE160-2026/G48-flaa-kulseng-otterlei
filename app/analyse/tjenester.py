"""Tjenestene i analyse (FR-6, FR-7, FR-9, FR-10, FR-14, FR-16, AD-2, AD-8, AD-10, AD-22).

Views i `analyse` kaller bare disse funksjonene (AD-2). Alt hentes med
brukeren fra forespørselen, aldri med en ID fra adressen (AD-10).

- `siste_steg(bruker)`: det siste steget brukeren kan nå, lest av radene i
  databasen: 1 uten CV, 2 med CV, 3 med `Analyse` og 4 med `Brev`. Dette er
  det eneste stedet steget regnes ut (AD-22). Story 2.2 bruker funksjonen
  for `/` og etter innlogging.
- `sti_til_siste_steg(bruker)`: stien til det steget, fra
  `kjerne.fremdrift.STEG`, så stiene ikke skrives på nytt her.
- `hent_brev(bruker)`: brevet til brukeren, eller `None`. Avsnitt og punkter
  som er tomme etter `strip()`, er fjernet (beslutning 3A i spec-en for
  story 5.3, issue #108). Endringen gjelder bare objektet som returneres og
  lagres ikke.
- `brevtekst(brev)`: teksten i tekstfeltet i steg 4 (story 5.5). Fullt utkast
  har én tom linje mellom avsnittene, og kun forslag har ett punkt per linje
  med «– » foran, etter `Brev.svarform` (AD-8). Eksporten i Epic 7 deler
  teksten tilbake på tomme linjer og linjeskift. Derfor blir tomme linjer inne
  i et avsnitt til ett linjeskift, og linjeskift inne i et punkt til mellomrom.
- `steg4_kontekst(brev, *, tekst=None, skjema=None, nytt_brev=False,
  nytt_brev_skjema=None)`: konteksten til malen for steg 4
  (`analyse/brev.html`). Både `analyse.views.brev` og eksporten i
  `eksport.views` bruker den, så siden bygges ett sted (story 7.2). Uten
  `tekst` står teksten fra `brevtekst(brev)` i feltet. Ved feil i eksporten
  gir viewet teksten brukeren sendte og skjemaet med feilene. `skjema` er
  skjemaet feiloppsummeringen leser. `nytt_brev_skjema` er `BrevSkjema` i
  `<details>` «Vil du ha et annet utkast?» (story 5.6, UX-DR24). Uten det
  lages skjemaet med tone og svarform fra `brev` (AD-8) og `fra=steg4`.
- `slett_analyse(bruker)`: sletter analysen til brukeren ved «Start ny søknad»
  (story 5.7, FR-16). `CASCADE` tar `Brev` og `CVForbedring`, og `CV`
  beholdes (AD-8). Uten analyse gjør den ingenting.
- `eksempelpar_i_testmodus()`: parene eksempelknappene i steg 1 kan bruke
  (story 2.4, FR-9, FR-10). `PAR_I_TESTMODUS` (A, B og C) i testmodus, ellers
  ingen (AD-14). D brukes bare i evalueringen (AD-6).
- `steg2_startverdier(bruker)`: det som står i skjemaet i steg 2 når siden
  vises (story 3.2 og 3.3, UX-DR12, AD-22). Finnes en `Analyse`, fylles
  annonsen, språket og de ønskede nøkkelordene inn fra den, med komma og
  mellomrom mellom nøkkelordene. Uten `Analyse` fylles annonsen til
  eksempelparet inn når CV-teksten er referanseteksten til A, B eller C
  (`ki.eksempelpar.finn_eksempelpar`, AD-6).
- `steg2_kontekst(skjema, steg)`: konteksten til malen for steg 2
  (`analyse/annonse.html`). `steg` er `siste_steg(bruker)`, som viewet
  allerede har regnet ut. Varselet står når en `Analyse` finnes, altså når
  `steg` er 3 eller mer (UX-DR11). Personvernpåminnelsen (UX-DR14, AD-5).
- `kjor_analyse(bruker, annonse, sprak, onskede)`: «Analyser» (story 3.3,
  4.2 og 4.6, FR-5, FR-19, FR-20, FR-21, AD-7, AD-8, AD-12). Finner
  nøkkelordene i annonsen, leser CV-teksten og kjører `nokkelord.match` på
  den. Så kjøres `ki.hent_klient().gap_analyse` og, når den har lyktes,
  `nokkelord_forklaring` med nøkkelordresultatet, begge inne i `ki_las`,
  utenfor transaksjonen (story 4.6). Deretter leses CV-en på nytt i én kort
  `transaction.atomic`, som sjekker at teksten er uendret, sletter den gamle
  `Analyse` (og med den `Brev` og `CVForbedring` gjennom `CASCADE`) og
  lagrer den nye med gap-analysen og forklaringen (`model_dump(mode="json")`,
  AD-9). `IkkeITestmodus` i gap-analysen lagrer analysen uten KI-felt og med
  `ki_status="ikke_i_testmodus"` (story 4.3). Andre `KIFeil` i
  gap-analysen lagrer ingenting og blir `BrukerFeil` med teksten fra
  `kjerne/meldinger.py` (AD-20). En opptatt lås gir også `BrukerFeil`. En
  `KIFeil` i forklaringen lagrer analysen med
  `ki_status="forklaring_feilet"`.
- `steg3_kontekst(bruker, skjema=None)`: konteksten til malen for steg 3
  (`analyse/resultat.html`), eller `None` uten `Analyse`. Resultatet leses
  med `Nokkelordresultat.model_validate()` og gap-analysen med
  `GapAnalyse.model_validate()` (AD-9). Kravene som matcher, står først
  (UX-DR16). Fra story 6.2 har den også CV-forslagene, lest med
  `CVForslag.model_validate()`, og for hvert forslag om `del_av_cv` står
  ordrett i CV-teksten (`kjerne.tekst.normaliser`, issue #97). Fra story
  4.6 har den forklaringen, lest med `Forklaring.model_validate()`, og om
  forklaringen feilet.
  Med `ki_status="ikke_i_testmodus"` og en CV som er et
  eksempelpar, var det annonsen som ikke passet, og teksten ber brukeren lime
  inn annonsen til eksempelet (`eksempel_par`, gjennomgangen av PR #154). Uten `skjema` lages
  `BrevSkjema` med valgene fra det siste `Brev`, eller formell og fullt
  utkast første gang (FR-4, AD-8, story 5.4), og med `fra=steg3` (story
  5.6). `lag_soknad` sier om kortet «Hvordan vil du ha søknaden?» vises.
  Det vises ikke med egen CV i testmodus, eller når CV-en og annonsen
  ikke er samme eksempelpar (FR-11). Skjemaet står i
  konteksten også da, så en feil fra en direkte `POST` vises i
  feiloppsummeringen.
- `lag_cv_forbedring(bruker)`: «Vis forslag til CV-en» (story 6.2, FR-18,
  AD-8, AD-12). Leser analysen og CV-teksten, lager `mangler` med
  `ki.mangler.samle_mangler` og kjører `ki.hent_klient().cv_forbedring` inne
  i `ki_las`, utenfor transaksjonen, som `kjor_analyse`. Deretter hentes
  analysen på nytt i én kort `transaction.atomic`, og bare `CVForbedring`
  overskrives. `IkkeITestmodus` gir `BrukerFeil` med FR-11-meldingen, og
  andre `KIFeil` gir teksten fra `ki_feilmelding` (AD-20).
- `lag_forklaring(bruker)`: «Prøv forklaringen igjen» (story 4.6, FR-21,
  AD-8). Kjører bare `nokkelord_forklaring` på nytt, og bare når
  `ki_status` er `forklaring_feilet`, på samme måte som
  `lag_cv_forbedring`. Overskriver `forklaring` og setter `ki_status` til
  `ok`.
- `lag_brev(bruker, tone, svarform)`: «Lag søknad» (story 5.4, FR-6, FR-7,
  AD-3, AD-8, AD-12). Kaller `ki.hent_klient().brev(...)` inne i
  `ki_las(bruker.id)`, utenfor databasetransaksjonen, med `mangler` fra
  `ki.mangler.samle_mangler()`. Lagrer så `Brev` i en kort
  `transaction.atomic` og erstatter det gamle. Ved feil kastes `BrukerFeil`,
  og ingenting lagres eller slettes. Gir `None` uten `Analyse`, også når
  analysen er slettet eller erstattet i en annen fane mens KI jobbet.
- `ki_feil_til_bruker_feil(feil)`: det eneste stedet `KIFeil` oversettes til
  `BrukerFeil` med teksten fra `kjerne/meldinger.py` (AD-20). Story 4.2 og
  6.2 skal bruke den samme.
- `_gap_analyse(analyse)`: den lagrede gap-analysen (story 4.2), som
  `lag_brev` bygger `mangler` på. Uten gap-analyse (egen CV i testmodus)
  gir den `GapAnalyse(krav=[])`, og `mangler` blir bare nøkkelordene som
  mangler.
- `bruk_eksempelpar(bruker, par)`: lagrer CV-fila til paret som brukerens
  CV med `dokumenter.tjenester.lagre_cv` (story 2.4, FR-10). Teksten blir
  da `les_cv()` på parets CV-fil, som er referanseteksten (AD-6). En CV
  brukeren har fra før, erstattes, og analysen slettes med den (AD-8).

`analyse` kan lese `dokumenter`, men ikke omvendt (AD-2). Views importerer
aldri `ki`, så eksempelparene hentes her (AD-2).
"""

import re

from django.db import transaction

import ki
import nokkelord
from analyse.forms import FRA_STEG3, FRA_STEG4, BrevSkjema
from analyse.models import Analyse, Brev, CVForbedring, KIStatus
from dokumenter.models import CV
from dokumenter.tjenester import lagre_cv
from ki import modeller as ki_modeller
from ki.eksempelpar import PAR_I_TESTMODUS, finn_eksempelpar, hent_eksempelpar
from ki.mangler import samle_mangler
from ki.modeller import CVForslag, Forklaring, GapAnalyse
from ki.port import IkkeITestmodus, KIFeil, KIForbruksgrense, KIUgyldigNokkel
from kjerne import meldinger
from kjerne.feil import BrukerFeil
from kjerne.fremdrift import STEG
from kjerne.grenser import ANNONSE_MAKS, BREV_MAKS
from kjerne.las import ki_las
from kjerne.tekst import normaliser
from kjerne.testmodus import er_testmodus
from kjerne.valg import Svarform
from nokkelord.modeller import Nokkelordresultat

PUNKTTEGN = "– "
_TOMME_LINJER = re.compile(r"[ \t]*\n\s*\n\s*")
_LINJESKIFT = re.compile(r"\s*\n\s*")


def siste_steg(bruker) -> int:
    """1 uten CV, 2 med CV, 3 med `Analyse` og 4 med `Brev` (AD-22)."""
    if Brev.objects.filter(analyse__cv__bruker=bruker).exists():
        return 4
    if Analyse.objects.filter(cv__bruker=bruker).exists():
        return 3
    if CV.objects.filter(bruker=bruker).exists():
        return 2
    return 1


def sti_til_siste_steg(bruker) -> str:
    """Stien til steget `siste_steg` gir, for eksempel «/cv/»."""
    return STEG[siste_steg(bruker) - 1].sti


def slett_analyse(bruker) -> None:
    """Sletter analysen til brukeren med brevet og CV-forslagene, men ikke CV-en (AD-8).

    `.only("pk")` gjør at feltene i analysen ikke leses før slettingen, så den
    virker også når krypterte felt ikke kan dekrypteres (AD-9, issue #136).
    """
    Analyse.objects.filter(cv__bruker=bruker).only("pk").delete()


def hent_brev(bruker) -> Brev | None:
    """Brevet til brukeren uten tomme avsnitt og punkter, eller `None`."""
    # Annonsen og nøkkelordene på analysen trengs ikke i steg 4 eller i
    # eksporten, så de leses og dekrypteres ikke (gjennomgangen av PR #147).
    brev = (
        Brev.objects.select_related("analyse")
        .defer(
            "analyse__annonse",
            "analyse__onskede_nokkelord",
            "analyse__nokkelordresultat",
            "analyse__gap_analyse",
            "analyse__forklaring",
        )
        .filter(analyse__cv__bruker=bruker)
        .first()
    )
    if brev is None:
        return None
    brev.avsnitt = [avsnitt for avsnitt in brev.avsnitt if avsnitt.strip()]
    brev.punkter = [punkt for punkt in brev.punkter if punkt.strip()]
    return brev


def brevtekst(brev: Brev) -> str:
    """Brevet som én tekst til tekstfeltet i steg 4, ut fra `Brev.svarform` (story 5.5)."""
    if brev.svarform == Svarform.KUN_FORSLAG:
        return "\n".join(
            PUNKTTEGN + _LINJESKIFT.sub(" ", punkt.strip()) for punkt in brev.punkter
        )
    return "\n\n".join(_TOMME_LINJER.sub("\n", avsnitt.strip()) for avsnitt in brev.avsnitt)


def steg4_kontekst(
    brev: Brev,
    *,
    tekst: str | None = None,
    skjema=None,
    nytt_brev: bool = False,
    nytt_brev_skjema: BrevSkjema | None = None,
) -> dict:
    """Konteksten til `analyse/brev.html` for brevet (story 5.3, 5.5, 5.6, 7.1 og 7.2)."""
    if nytt_brev_skjema is None:
        nytt_brev_skjema = BrevSkjema(
            initial={"tone": brev.tone, "svarform": brev.svarform, "fra": FRA_STEG4}
        )
    return {
        "brevtekst": brevtekst(brev) if tekst is None else tekst,
        "kun_forslag": brev.svarform == Svarform.KUN_FORSLAG,
        "sprak": brev.analyse.sprak,
        "brev_maks": BREV_MAKS,
        "kopier": {
            "knapp": meldinger.KOPIER_KNAPP,
            "ok": meldinger.KOPIERT,
            "markert": meldinger.KOPIER_MARKERT,
        },
        "skjema": skjema,
        "nytt_brev": nytt_brev,
        "nytt_brev_skjema": nytt_brev_skjema,
        "nytt_brev_erstatter": meldinger.NYTT_BREV_ERSTATTER,
        "aktivt_steg": 4,
        "siste_steg": 4,
    }


def eksempelpar_i_testmodus() -> tuple[str, ...]:
    """A, B og C i testmodus, ellers ingen (FR-10, AD-14)."""
    return PAR_I_TESTMODUS if er_testmodus() else ()


def bruk_eksempelpar(bruker, par: str) -> CV:
    """Lagrer CV-en til eksempelparet som brukerens CV (FR-10, AD-6, AD-8).

    Bare parene fra `eksempelpar_i_testmodus()` kan brukes. Andre gir
    `ValueError`, og ingenting lagres. Viewet sjekker det først og gir 404.
    """
    if par not in eksempelpar_i_testmodus():
        raise ValueError(f"Eksempelparet kan ikke brukes her: {par!r}")
    cv_fil = hent_eksempelpar(par).cv_fil
    return lagre_cv(bruker, cv_fil.name, cv_fil.read_bytes())


def steg2_startverdier(bruker) -> dict:
    """Startverdiene i skjemaet i steg 2: fra analysen eller eksempelparet (AD-6, AD-22).

    Uten CV (for eksempel slettet i en annen fane) er det ingen startverdier.
    """
    analyse = (
        Analyse.objects.filter(cv__bruker=bruker)
        .only("sprak", "annonse", "onskede_nokkelord")
        .first()
    )
    if analyse is not None:
        return {
            "annonse": analyse.annonse,
            "sprak": analyse.sprak,
            "onskede_nokkelord": ", ".join(analyse.onskede_nokkelord),
        }
    cv = CV.objects.filter(bruker=bruker).only("tekst").first()
    par = finn_eksempelpar(cv.tekst) if cv is not None else None
    if par is None:
        return {}
    return {"annonse": hent_eksempelpar(par).annonse.strip()}


def steg2_kontekst(skjema, steg: int) -> dict:
    """Konteksten til `analyse/annonse.html` (story 3.2, UX-DR11 – UX-DR14).

    `steg` er `siste_steg(bruker)`. Med 3 eller mer finnes en `Analyse` (AD-22).
    """
    return {
        "skjema": skjema,
        "har_analyse": steg >= 3,
        "analysen_erstattes": meldinger.ANALYSEN_ERSTATTES,
        "personvern_paminnelse": meldinger.PERSONVERN_PAMINNELSE,
        "personvern_les_mer": meldinger.PERSONVERN_LES_MER,
        "testmodus_paminnelse": meldinger.TESTMODUS_PAMINNELSE,
        "annonse_maks": ANNONSE_MAKS,
        "aktivt_steg": 2,
        "siste_steg": steg,
    }


def ki_feilmelding(feil: KIFeil) -> str:
    """Teksten brukeren ser når et KI-kall feiler (AD-20, UX-DR31)."""
    if isinstance(feil, KIForbruksgrense):
        return meldinger.KI_FORBRUKSGRENSE
    if isinstance(feil, KIUgyldigNokkel):
        return meldinger.KI_UGYLDIG_NOKKEL
    return meldinger.KI_FEILET


def kjor_analyse(bruker, annonse: str, sprak: str, onskede: list[str]) -> Analyse | None:
    """Kjører nøkkelordanalysen, gap-analysen og forklaringen og lagrer dem som den nye analysen (FR-5, FR-21, AD-8, AD-12).

    `annonse`, `sprak` og `onskede` kommer fra `AnnonseSkjema` i steg 2.
    Nøkkelordene i annonsen finnes først, og CV-teksten leses uten
    transaksjon og matches mot dem. Hvert KI-kall kan ta opptil 60 sekunder,
    og «Analyser» gjør opptil to (gap-analysen og forklaringen), så de kjøres
    i `ki_las` utenfor transaksjonen (AD-12). Så leses CV-en på nytt i en
    kort `transaction.atomic` (SQLite med IMMEDIATE, som `lagre_cv_tekst`),
    der bare sjekken av CV-teksten, slettingen og lagringen skjer.

    - Uten CV, før eller etter KI-kallet (for eksempel slettet i en annen
      fane), lagres ingenting, og svaret er `None`.
    - Er CV-en byttet eller teksten endret mens KI-kallet gikk, ville
      gap-analysen gjelde en gammel tekst (AD-8). Da lagres ingenting, og
      svaret er `None`.
    - `IkkeITestmodus` (egen CV i testmodus, story 4.3) lagrer analysen uten
      gap-analyse og med `ki_status="ikke_i_testmodus"`.
    - Andre `KIFeil` i gap-analysen og en opptatt lås gir `BrukerFeil`.
      Ingenting lagres, og en analyse fra før beholdes (NFR-5).
    - Når gap-analysen har lyktes, kjøres `nokkelord_forklaring` i samme lås
      med nøkkelordresultatet (story 4.6). En `KIFeil` der lagrer analysen
      med gap-analysen og `ki_status="forklaring_feilet"`. Ga annonsen ingen
      nøkkelord, er det ingenting å forklare, og kallet gjøres ikke.
    """
    funnet_i_annonsen = nokkelord.finn_nokkelord(annonse, onskede)
    cv = CV.objects.only("pk", "tekst").filter(bruker=bruker).first()
    if cv is None:
        return None
    # Resultatet regnes ut før KI-kallene, så forklaringen gjelder det samme
    # resultatet som lagres. Transaksjonen sjekker at teksten er uendret
    # (story 4.6, AD-7).
    resultat = nokkelord.match(cv.tekst, funnet_i_annonsen)

    gap = None
    forklaring = None
    ki_status = KIStatus.OK
    with ki_las(bruker.pk):
        klient = ki.hent_klient()
        try:
            gap = klient.gap_analyse(cv.tekst, annonse, sprak)
        except IkkeITestmodus:
            ki_status = KIStatus.IKKE_I_TESTMODUS
        except KIFeil as feil:
            raise BrukerFeil(ki_feilmelding(feil)) from None
        if gap is not None and (resultat.funnet or resultat.mangler):
            try:
                forklaring = klient.nokkelord_forklaring(cv.tekst, annonse, sprak, resultat)
            except KIFeil:
                ki_status = KIStatus.FORKLARING_FEILET

    with transaction.atomic():
        naa = CV.objects.only("pk", "tekst").filter(bruker=bruker).first()
        if naa is None or naa.pk != cv.pk or naa.tekst != cv.tekst:
            return None
        Analyse.objects.filter(cv=naa).only("pk").delete()
        return Analyse.objects.create(
            cv=naa,
            sprak=sprak,
            annonse=annonse,
            onskede_nokkelord=list(onskede),
            nokkelordresultat=resultat.model_dump(mode="json"),
            gap_analyse=gap.model_dump(mode="json") if gap is not None else None,
            forklaring=forklaring.model_dump(mode="json") if forklaring is not None else None,
            ki_status=ki_status,
        )


def lag_cv_forbedring(bruker) -> CVForbedring | None:
    """Lager CV-forslagene og lagrer dem på analysen (FR-18, AD-8, AD-12, story 6.2).

    Analysen og CV-teksten leses uten transaksjon, og KI-kallet kjøres i
    `ki_las` utenfor transaksjonen. Så hentes analysen på nytt i en kort
    `transaction.atomic`, der bare `CVForbedring` overskrives. Analysen og
    brevet røres ikke.

    - Uten analyse, før eller etter KI-kallet, lagres ingenting, og svaret er
      `None`. Er analysen byttet ut mens kallet gikk (ny analyse eller ny
      CV-tekst i en annen fane), gjelder forslagene en gammel analyse, så
      ingenting lagres, og svaret er også `None`.
    - Uten gap-analyse (egen CV i testmodus, rader fra før story 4.2) lages
      `mangler` med en tom `GapAnalyse` (Ole 2026-12-09).
    - `IkkeITestmodus` gir `BrukerFeil` med `meldinger.IKKE_I_TESTMODUS`,
      andre `KIFeil` og en opptatt lås gir `BrukerFeil` med teksten fra
      `kjerne/meldinger.py`. Ingenting lagres, og forslag fra før beholdes
      (NFR-5, AD-20).
    """
    analyse = (
        Analyse.objects.select_related("cv")
        .only(
            "pk",
            "sprak",
            "annonse",
            "nokkelordresultat",
            "gap_analyse",
            "cv__id",
            "cv__tekst",
        )
        .filter(cv__bruker=bruker)
        .first()
    )
    if analyse is None:
        return None
    gap = (
        GapAnalyse.model_validate(analyse.gap_analyse)
        if analyse.gap_analyse is not None
        else GapAnalyse(krav=[])
    )
    mangler = samle_mangler(gap, Nokkelordresultat.model_validate(analyse.nokkelordresultat))

    with ki_las(bruker.pk):
        try:
            svar = ki.hent_klient().cv_forbedring(
                analyse.cv.tekst, analyse.annonse, analyse.sprak, mangler
            )
        except IkkeITestmodus:
            raise BrukerFeil(meldinger.IKKE_I_TESTMODUS) from None
        except KIFeil as feil:
            raise BrukerFeil(ki_feilmelding(feil)) from None

    with transaction.atomic():
        naa = Analyse.objects.only("pk").filter(cv__bruker=bruker).first()
        if naa is None or naa.pk != analyse.pk:
            return None
        forbedring, _ = CVForbedring.objects.update_or_create(
            analyse=naa,
            defaults={"forslag": [f.model_dump(mode="json") for f in svar.forslag]},
        )
        return forbedring


def lag_forklaring(bruker) -> Analyse | None:
    """«Prøv forklaringen igjen»: kjører bare forklaringen på nytt (FR-21, AD-8, AD-12, story 4.6).

    Bare en analyse med `ki_status="forklaring_feilet"` får et KI-kall. Ellers
    er svaret `None`, og ingenting endres, så et dobbelt trykk ikke koster et
    nytt kall, og viewet sender til siste steg. Analysen og CV-teksten leses
    uten transaksjon, og KI-kallet kjøres i `ki_las`, som `lag_cv_forbedring`.
    Så hentes analysen på nytt i en kort `transaction.atomic`, og bare
    `forklaring` og `ki_status` overskrives. Gap-analysen og nøkkelordene
    endres ikke.

    - Er analysen byttet ut mens kallet gikk, lagres ingenting, og svaret er
      `None`.
    - `IkkeITestmodus` gir `BrukerFeil` med `meldinger.IKKE_I_TESTMODUS`, og
      andre `KIFeil` og en opptatt lås gir `BrukerFeil` med teksten fra
      `kjerne/meldinger.py`. Ingenting lagres (NFR-5, AD-20).
    """
    analyse = (
        Analyse.objects.select_related("cv")
        .only("pk", "sprak", "annonse", "nokkelordresultat", "ki_status", "cv__id", "cv__tekst")
        .filter(cv__bruker=bruker)
        .first()
    )
    if analyse is None or analyse.ki_status != KIStatus.FORKLARING_FEILET:
        return None
    resultat = Nokkelordresultat.model_validate(analyse.nokkelordresultat)

    with ki_las(bruker.pk):
        try:
            forklaring = ki.hent_klient().nokkelord_forklaring(
                analyse.cv.tekst, analyse.annonse, analyse.sprak, resultat
            )
        except IkkeITestmodus:
            raise BrukerFeil(meldinger.IKKE_I_TESTMODUS) from None
        except KIFeil as feil:
            raise BrukerFeil(ki_feilmelding(feil)) from None

    with transaction.atomic():
        naa = Analyse.objects.only("pk").filter(cv__bruker=bruker).first()
        if naa is None or naa.pk != analyse.pk:
            return None
        naa.forklaring = forklaring.model_dump(mode="json")
        naa.ki_status = KIStatus.OK
        naa.save(update_fields=["forklaring", "ki_status"])
        return naa


def _cv_forslag(analyse: Analyse) -> list[dict] | None:
    """CV-forslagene til analysen med `i_cv` per forslag, eller `None` uten forslag (story 6.2).

    `i_cv` er usann når `del_av_cv` er tom eller ikke står ordrett i
    CV-teksten etter `normaliser` (issue #97). Et tomt utdrag regnes ikke som
    funnet, fordi `"" in tekst` alltid er sant (gjennomgangen av 6.1, B4).
    """
    forbedring = CVForbedring.objects.filter(analyse=analyse).only("forslag").first()
    if forbedring is None:
        return None
    # CV-en kan være slettet i en annen fane mellom spørringene. Da finnes
    # heller ikke analysen lenger, så det er ingen forslag å vise
    # (gjennomgangen av 6.2).
    cv = CV.objects.only("tekst").filter(pk=analyse.cv_id).first()
    if cv is None:
        return None
    cv_tekst = normaliser(cv.tekst)
    liste = []
    for rad in forbedring.forslag:
        forslag = CVForslag.model_validate(rad)
        utdrag = normaliser(forslag.del_av_cv)
        liste.append(
            {
                "del_av_cv": forslag.del_av_cv,
                "forslag": forslag.forslag,
                "i_cv": bool(utdrag) and utdrag in cv_tekst,
            }
        )
    return liste


def _kan_lage_brev(cv_tekst: str) -> bool:
    """Usann bare i testmodus med en CV som ikke er A, B eller C (FR-11, AD-6)."""
    return not er_testmodus() or finn_eksempelpar(cv_tekst) is not None


def steg3_kontekst(bruker, skjema: BrevSkjema | None = None) -> dict | None:
    """Konteksten til `analyse/resultat.html`, eller `None` uten `Analyse` (story 3.3, 4.2, 4.6, 5.4 og 6.2, UX-DR16, UX-DR17, UX-DR19)."""
    analyse = (
        Analyse.objects.filter(cv__bruker=bruker)
        .only(
            "cv_id",
            "sprak",
            "onskede_nokkelord",
            "nokkelordresultat",
            "gap_analyse",
            "forklaring",
            "ki_status",
        )
        .first()
    )
    if analyse is None:
        return None
    resultat = Nokkelordresultat.model_validate(analyse.nokkelordresultat)
    krav = []
    if analyse.gap_analyse is not None:
        gap = GapAnalyse.model_validate(analyse.gap_analyse)
        # Stabil sortering: matcher først, ellers rekkefølgen fra KI (UX-DR16).
        krav = sorted(gap.krav, key=lambda k: k.status != "matcher")
    antall_dekket = sum(1 for k in krav if k.status == "matcher")
    cv_forslag = _cv_forslag(analyse)
    forklaring = (
        Forklaring.model_validate(analyse.forklaring) if analyse.forklaring is not None else None
    )
    ikke_i_testmodus = analyse.ki_status == KIStatus.IKKE_I_TESTMODUS
    if skjema is None:
        brev = Brev.objects.filter(analyse=analyse).only("tone", "svarform").first()
        startverdier = {"tone": brev.tone, "svarform": brev.svarform} if brev else {}
        skjema = BrevSkjema(initial={**startverdier, "fra": FRA_STEG3})
    # CV-teksten leses bare i testmodus, der den avgjør om kortet vises, og
    # når analysen ikke fant lagrede svar.
    cv = None
    if er_testmodus() or ikke_i_testmodus:
        cv = CV.objects.filter(bruker=bruker).only("tekst").first()
    if er_testmodus():
        # Uten lagrede svar for CV-en og annonsen sammen gir «Lag søknad» bare
        # FR-11-meldingen, så kortet vises ikke (sammenfletting av 4.2 og 5.4).
        lag_soknad = cv is not None and _kan_lage_brev(cv.tekst) and not ikke_i_testmodus
    else:
        lag_soknad = True
    # Er CV-en fra et eksempel, var det annonsen som ikke passet. Da skal
    # brukeren lime inn annonsen til eksempelet, ikke bytte CV (PR #154).
    eksempel_par = None
    if ikke_i_testmodus and cv is not None:
        eksempel_par = finn_eksempelpar(cv.tekst)
    return {
        "resultat": resultat,
        "antall_funnet": len(resultat.funnet),
        "antall_totalt": len(resultat.funnet) + len(resultat.mangler),
        "ingen_nokkelord": meldinger.INGEN_NOKKELORD,
        "sprak": analyse.sprak,
        # En tom gap-analyse gir ikke kortet, så siden aldri viser «0 av 0».
        "har_gap": bool(krav),
        "krav": krav,
        "krav_dekket": meldinger.KRAV_DEKKET.format(dekket=antall_dekket, totalt=len(krav)),
        "ikke_i_testmodus": ikke_i_testmodus,
        "eksempel_par": eksempel_par,
        "ikke_i_testmodus_tekst": (
            meldinger.IKKE_I_TESTMODUS_ANNEN_ANNONSE.format(par=eksempel_par)
            if eksempel_par
            else meldinger.IKKE_I_TESTMODUS
        ),
        "readme_tekst": meldinger.README_KI_MODUS_TEKST,
        "readme_url": meldinger.README_KI_MODUS_URL,
        "prov_eksempel_a": meldinger.PROV_EKSEMPEL_A,
        # CV-forslagene (story 6.2). cv_forslag er None før første kall, og
        # en tom liste når KI ikke fant noen forslag.
        "cv_forslag": cv_forslag,
        "har_cv_forslag": cv_forslag is not None,
        "cv_forslag_tittel": meldinger.CV_FORSLAG_TITTEL,
        "cv_forslag_ingen": meldinger.CV_FORSLAG_INGEN,
        "cv_forslag_knapp": (
            meldinger.CV_FORSLAG_NYE if cv_forslag is not None else meldinger.CV_FORSLAG_VIS
        ),
        "cv_sitat_ikke_funnet": meldinger.CV_SITAT_IKKE_FUNNET,
        # KI-forklaringen av nøkkelordene (story 4.6). Merknaden om egne
        # nøkkelord står bare i testmodus, der forklaringen er det lagrede
        # svaret for eksempelparet uten ønskede nøkkelord (AD-7).
        "forklaring": forklaring,
        "har_forklaring": forklaring is not None,
        "forklaring_tittel": meldinger.FORKLARING_TITTEL,
        "egne_nokkelord_merknad": (
            meldinger.TESTMODUS_EGNE_NOKKELORD
            if forklaring is not None and er_testmodus() and analyse.onskede_nokkelord
            else ""
        ),
        "forklaring_feilet": analyse.ki_status == KIStatus.FORKLARING_FEILET,
        "forklaring_feilet_tekst": meldinger.FORKLARING_FEILET,
        "forklaring_prov_igjen": meldinger.FORKLARING_PROV_IGJEN,
        "eksempel_erstatter": meldinger.EKSEMPEL_ERSTATTER,
        "skjema": skjema,
        "lag_soknad": lag_soknad,
        "aktivt_steg": 3,
        # max(): slettes analysen i en annen fane mellom spørringene, ville
        # siste_steg gitt 1 eller 2, og fremdriftslinjen kastet ValueError
        # (gjennomgangen av PR #147).
        "siste_steg": max(3, siste_steg(bruker)),
    }


def ki_feil_til_bruker_feil(feil: KIFeil) -> BrukerFeil:
    """`BrukerFeil` med teksten for feiltypen fra `kjerne/meldinger.py` (AD-20, UX-DR31).

    Tidsavbrudd, utilgjengelig tjeneste, ugyldig svar og andre `KIFeil` gir
    `KI_FEILET`.
    """
    if isinstance(feil, KIUgyldigNokkel):
        return BrukerFeil(meldinger.KI_UGYLDIG_NOKKEL)
    if isinstance(feil, KIForbruksgrense):
        return BrukerFeil(meldinger.KI_FORBRUKSGRENSE)
    if isinstance(feil, IkkeITestmodus):
        return BrukerFeil(meldinger.IKKE_I_TESTMODUS)
    return BrukerFeil(meldinger.KI_FEILET)


def _gap_analyse(analyse: Analyse) -> ki_modeller.GapAnalyse:
    """Den lagrede gap-analysen til analysen (story 4.2), som `lag_brev` bygger `mangler` på.

    Uten gap-analyse (egen CV i testmodus, story 4.3) gir den en tom
    `GapAnalyse`, så `mangler` bare blir nøkkelordene som mangler.
    """
    if analyse.gap_analyse is None:
        return ki_modeller.GapAnalyse(krav=[])
    return GapAnalyse.model_validate(analyse.gap_analyse)


def lag_brev(bruker, tone: str, svarform: str) -> Brev | None:
    """Lager brevet med KI og lagrer det som brukerens `Brev` (FR-6, FR-7, AD-3, AD-8, AD-12).

    `tone` og `svarform` kommer fra `BrevSkjema`. Språket og de ønskede
    nøkkelordene kommer fra analysen. Til KI sendes bare CV-teksten,
    annonsen, innstillingene og `mangler` (AD-5).

    KI-kallet gjøres inne i `ki_las(bruker.id)` og utenfor en
    databasetransaksjon. Er låsen opptatt, kastes `BrukerFeil` med
    `KI_OPPTATT`. En `KIFeil` blir `BrukerFeil` med
    `ki_feil_til_bruker_feil`. Med egen CV i testmodus kastes `BrukerFeil`
    med `IKKE_I_TESTMODUS` uten noe KI-kall (FR-11). Ved feil lagres eller
    slettes ingenting, så et tidligere `Brev` står (AD-8).

    Etter KI-kallet lagres brevet i en kort `transaction.atomic`, der det
    gamle `Brev` slettes og det nye lages. `svarform` lagres fra argumentet,
    ikke fra KI-svaret, fordi koden setter svarformen (`ki.modeller.Brev`). Er analysen slettet eller
    erstattet i en annen fane mens KI jobbet, lagres ingenting, og svaret er
    `None`, som uten `Analyse`.
    """
    analyse = (
        Analyse.objects.select_related("cv")
        .only(
            "sprak",
            "annonse",
            "onskede_nokkelord",
            "nokkelordresultat",
            "gap_analyse",
            "cv",
            "cv__tekst",
        )
        .filter(cv__bruker=bruker)
        .first()
    )
    if analyse is None:
        return None
    cv_tekst = analyse.cv.tekst
    if not _kan_lage_brev(cv_tekst):
        raise BrukerFeil(meldinger.IKKE_I_TESTMODUS)

    resultat = Nokkelordresultat.model_validate(analyse.nokkelordresultat)
    mangler = samle_mangler(_gap_analyse(analyse), resultat)
    innstillinger = ki_modeller.Innstillinger(
        sprak=analyse.sprak,
        tone=tone,
        svarform=svarform,
        onskede_nokkelord=list(analyse.onskede_nokkelord),
    )
    try:
        with ki_las(bruker.id):
            svar = ki.hent_klient().brev(cv_tekst, analyse.annonse, innstillinger, mangler)
    except KIFeil as feil:
        raise ki_feil_til_bruker_feil(feil) from feil

    data = svar.model_dump(mode="json")
    with transaction.atomic():
        if not Analyse.objects.filter(pk=analyse.pk).exists():
            return None
        Brev.objects.filter(analyse_id=analyse.pk).delete()
        return Brev.objects.create(
            analyse_id=analyse.pk,
            svarform=svarform,
            tone=tone,
            avsnitt=data["avsnitt"],
            punkter=data["punkter"],
        )

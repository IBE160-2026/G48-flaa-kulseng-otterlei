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
  FR-19, FR-20, AD-7, AD-8). Finner nøkkelordene i annonsen med
  `nokkelord.finn_nokkelord` og sjekker dem mot den lagrede CV-teksten med
  `nokkelord.match`. Den gamle `Analyse` slettes (og med den `Brev` og
  `CVForbedring` gjennom `CASCADE`), og den nye lagres i samme korte
  `transaction.atomic` som CV-teksten leses i (AD-12). Resultatet lagres med
  `model_dump(mode="json")` (AD-9). Ingen KI-kall før Epic 4.
- `steg3_kontekst(bruker, skjema=None)`: konteksten til malen for steg 3
  (`analyse/resultat.html`), eller `None` uten `Analyse`. Resultatet leses
  med `Nokkelordresultat.model_validate()` (AD-9). Uten `skjema` lages
  `BrevSkjema` med valgene fra det siste `Brev`, eller formell og fullt
  utkast første gang (FR-4, AD-8, story 5.4), og med `fra=steg3` (story
  5.6). `lag_soknad` sier om kortet «Hvordan vil du ha søknaden?» vises.
  Det vises ikke med egen CV i testmodus (FR-11). Skjemaet står i
  konteksten også da, så en feil fra en direkte `POST` vises i
  feiloppsummeringen.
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
- `_gap_analyse(analyse)`: gap-analysen `lag_brev` bygger `mangler` på. Til
  story 4.2 er bygget, finnes ingen gap-analyse, så den gir
  `GapAnalyse(krav=[])`, og `mangler` blir bare nøkkelordene som mangler
  (beslutning i spec-en for story 5.4). Story 4.2 bytter den ut.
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
from analyse.models import Analyse, Brev
from dokumenter.models import CV
from dokumenter.tjenester import lagre_cv
from ki import modeller as ki_modeller
from ki.eksempelpar import PAR_I_TESTMODUS, finn_eksempelpar, hent_eksempelpar
from ki.mangler import samle_mangler
from ki.port import IkkeITestmodus, KIFeil, KIForbruksgrense, KIUgyldigNokkel
from kjerne import meldinger
from kjerne.feil import BrukerFeil
from kjerne.fremdrift import STEG
from kjerne.grenser import ANNONSE_MAKS, BREV_MAKS
from kjerne.las import ki_las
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
        .defer("analyse__annonse", "analyse__onskede_nokkelord", "analyse__nokkelordresultat")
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


def kjor_analyse(bruker, annonse: str, sprak: str, onskede: list[str]) -> Analyse | None:
    """Kjører nøkkelordanalysen og lagrer den som den nye analysen (FR-19, FR-20, AD-7, AD-8).

    `annonse`, `sprak` og `onskede` kommer fra `AnnonseSkjema` i steg 2.
    Nøkkelordene i annonsen finnes før transaksjonen, fordi det kan ta opptil
    et sekund for en lang annonse og ikke trenger CV-en. CV-teksten leses i
    samme transaksjon som analysen lagres, så en ny CV eller rettet tekst i
    en annen fane ikke kan komme imellom (SQLite med IMMEDIATE, som
    `lagre_cv_tekst`). Inne i transaksjonen er bare `match`, slettingen og
    lagringen, så den er kort (AD-12). Uten CV (for
    eksempel slettet i en annen fane) lagres ingenting, og svaret er `None`.
    """
    funnet_i_annonsen = nokkelord.finn_nokkelord(annonse, onskede)
    with transaction.atomic():
        cv = CV.objects.only("tekst").filter(bruker=bruker).first()
        if cv is None:
            return None
        resultat = nokkelord.match(cv.tekst, funnet_i_annonsen)
        Analyse.objects.filter(cv=cv).only("pk").delete()
        return Analyse.objects.create(
            cv=cv,
            sprak=sprak,
            annonse=annonse,
            onskede_nokkelord=list(onskede),
            nokkelordresultat=resultat.model_dump(mode="json"),
        )


def _kan_lage_brev(cv_tekst: str) -> bool:
    """Usann bare i testmodus med en CV som ikke er A, B eller C (FR-11, AD-6)."""
    return not er_testmodus() or finn_eksempelpar(cv_tekst) is not None


def steg3_kontekst(bruker, skjema: BrevSkjema | None = None) -> dict | None:
    """Konteksten til `analyse/resultat.html`, eller `None` uten `Analyse` (story 3.3 og 5.4, UX-DR17, UX-DR19)."""
    analyse = Analyse.objects.filter(cv__bruker=bruker).only("nokkelordresultat").first()
    if analyse is None:
        return None
    resultat = Nokkelordresultat.model_validate(analyse.nokkelordresultat)
    if skjema is None:
        brev = Brev.objects.filter(analyse=analyse).only("tone", "svarform").first()
        startverdier = {"tone": brev.tone, "svarform": brev.svarform} if brev else {}
        skjema = BrevSkjema(initial={**startverdier, "fra": FRA_STEG3})
    # CV-teksten leses bare i testmodus, der den avgjør om kortet vises.
    if er_testmodus():
        cv = CV.objects.filter(bruker=bruker).only("tekst").first()
        lag_soknad = cv is not None and _kan_lage_brev(cv.tekst)
    else:
        lag_soknad = True
    return {
        "resultat": resultat,
        "antall_funnet": len(resultat.funnet),
        "antall_totalt": len(resultat.funnet) + len(resultat.mangler),
        "ingen_nokkelord": meldinger.INGEN_NOKKELORD,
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
    """Gap-analysen til analysen. Tom til story 4.2 lagrer den (spec-en for story 5.4).

    Story 4.2 bytter ut denne funksjonen, så `lag_brev` også sender kravene
    som mangler.
    """
    return ki_modeller.GapAnalyse(krav=[])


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
        .only("sprak", "annonse", "onskede_nokkelord", "nokkelordresultat", "cv", "cv__tekst")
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

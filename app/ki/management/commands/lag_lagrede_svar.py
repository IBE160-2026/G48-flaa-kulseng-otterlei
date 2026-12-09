"""Lager de lagrede KI-svarene og evalueringsrapporten (FR-5, FR-10, NFR-11, SM-3, AD-6).

    python manage.py lag_lagrede_svar                         # alle operasjonene
    python manage.py lag_lagrede_svar --operasjon gap_analyse # bare én

Kommandoen er den eneste som lager filene i `testdata/eksempler/<par>/svar/`
(AD-6). Den kjører bare i KI-modus, fordi den spør Claude API, og hvert kall
koster penger. I samme kjøring skriver den en evalueringsrapport til
`docs/evaluering/<dato>.md`.

Svarene samles i minnet, og filene og rapporten skrives først når alle
kallene har lyktes. En KI-feil midt i kjøringen etterlater derfor de gamle
filene uendret.

`OPERASJONER` er lista over operasjonene, i den rekkefølgen de kjøres. Story
4.6 legger til sin her, med en funksjon som gir svarfilene, kallene og
rapportdelen. Funksjonen får resultatene fra operasjonene før den, så `brev`
og `cv_forbedring` kan bruke gap-analysene fra samme kjøring.

`brev` (story 5.2) lager 24 brev for A, B og C: to språk, to toner og to
svarformer. `mangler` lages med `samle_mangler()` av gap-analysen på brevets
språk og nøkkelordresultatet. Gap-analysen kommer fra samme kjøring, eller fra
den lagrede fila når bare `--operasjon brev` kjøres. Nøkkelordresultatet
lages av `nokkelord` i fasiten (Ole 2026-12-07). Par D får en gap-analyse og et brev (norsk, formelt, fullt
utkast) bare til rapporten.

`cv_forbedring` (story 6.1) lager 6 forslagslister for A, B og C: én per
språk. `mangler` lages på samme måte som for brevene, og gap-analysene kommer
fra samme kjøring eller fra de lagrede filene. Par D får en gap-analyse og
forslag på norsk bare til rapporten: 8 kall med `--operasjon cv_forbedring`.
I hele kjøringen brukes gap-analysen for D fra `brev`, så det blir 7 kall.

`nokkelord_forklaring` (story 4.6) lager 6 forklaringer for A, B og C: én per
språk. KI får nøkkelordresultatet fra fasiten (`_nokkelordresultat`). For A, B
og C er det testet mot `nokkelord.match`, så det er det samme resultatet som
steg 3 viser.
Operasjonen trenger ingen gap-analyse. Par D får en forklaring på norsk bare
til rapporten: 7 kall. `meta` i filene har resultatet KI fikk.

Til `les_cv` kommer i story 2.1, leses CV-teksten fra `cv_kilde.txt` eller
`cv.txt` med `eksempelpar.kildetekst()` (Ole 2026-12-07).
"""

import json
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from itertools import product
from datetime import date
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

import ki
from ki import eksempelpar, evaluering
from ki.mangler import samle_mangler
from ki.modeller import GapAnalyse, Innstillinger
from ki.port import KIFeil, KIKlient
from ki.prompt import prompt_hash
from kjerne import testmodus
from nokkelord.modeller import Nokkelordresultat

SPRAK = ("nb", "en")
TONER = ("formell", "uformell")
SVARFORMER = ("fullt_utkast", "kun_forslag")


@dataclass
class Resultat:
    """Det en operasjon gir: innholdet i svarfilene, kallene og rapportdelen.

    `gap` er gap-analysene per (par, språk), så `brev` kan bruke dem, og
    `gap_d` er gap-analysen for par D fra `brev`.
    """

    filer: dict[Path, dict]
    kall: list[evaluering.Kall]
    rapportdel: str
    cv_kilder: dict[str, str]
    gap: dict[tuple[str, str], GapAnalyse] = field(default_factory=dict)
    # Kallet og gap-analysen for par D, så `cv_forbedring` kan bruke den fra `brev`.
    gap_d: tuple[evaluering.Kall, GapAnalyse] | None = None


def _meta(operasjon: str, cv_kilde: str, dato: str) -> dict:
    return {
        "modell": settings.KI_MODELL,
        "prompt_hash": prompt_hash(operasjon),
        "cv_kilde": cv_kilde,
        "laget": dato,
    }


def _tokenbruk(klient: KIKlient) -> tuple[int | None, int | None]:
    """Tokenbruken i siste kall. Bare `ClaudeKlient` kjenner den."""
    bruk = getattr(klient, "siste_bruk", None)
    return (bruk.inn, bruk.ut) if bruk is not None else (None, None)


def _ki_feil(feil: KIFeil, hva: str, betalt: list[evaluering.Kall]) -> CommandError:
    """Feilmeldingen når et kall feiler: hva som feilet, og hva kjøringen har kostet (NFR-9)."""
    return CommandError(
        f"{type(feil).__name__} i {hva}: {feil} "
        f"Ingen filer er skrevet. {evaluering.oppsummer_kostnad(betalt)}"
    )


def _kall(klient: KIKlient, operasjon: str, par: str, innstillinger: str, start: float) -> evaluering.Kall:
    inn, ut = _tokenbruk(klient)
    return evaluering.Kall(
        operasjon, par, innstillinger, time.perf_counter() - start, inn, ut,
        modell=settings.KI_MODELL,
    )


def lag_gap_analyse(klient: KIKlient, dato: str, tidligere: list[Resultat]) -> Resultat:
    """Gap-analysen for A, B og C på norsk og engelsk: 6 kall (FR-5, SM-3).

    `tidligere` er resultatene fra operasjonene før denne, så feilmeldingen kan
    si hva hele kjøringen har kostet så langt (NFR-9).
    """
    filer: dict[Path, dict] = {}
    rader = []
    cv_kilder = {}
    gap_analyser = {}
    for par in eksempelpar.PAR_I_TESTMODUS:
        eksempel = eksempelpar.hent_eksempelpar(par)
        cv_tekst, cv_kilde = eksempelpar.kildetekst(par)
        cv_kilder[par] = cv_kilde
        for sprak in SPRAK:
            start = time.perf_counter()
            try:
                gap = klient.gap_analyse(cv_tekst, eksempel.annonse, sprak)
            except KIFeil as feil:
                betalt = [*_alle_kall(tidligere), *(k for k, _, _ in rader)]
                raise _ki_feil(feil, f"gap_analyse for par {par} ({sprak})", betalt) from None
            kall = _kall(klient, "gap_analyse", par, sprak, start)
            gap_analyser[(par, sprak)] = gap
            filer[eksempelpar.svarfil(par, "gap_analyse", sprak=sprak)] = {
                "meta": _meta("gap_analyse", cv_kilde, dato),
                "svar": gap.model_dump(mode="json"),
            }
            rader.append((kall, gap, evaluering.sammenlign_gap(eksempel.fasit, gap)))
    return Resultat(
        filer, [k for k, _, _ in rader], evaluering.gap_del(rader), cv_kilder, gap_analyser
    )


def _alle_kall(resultater: list[Resultat]) -> list[evaluering.Kall]:
    return [k for r in resultater for k in r.kall]


def _hent_gap(par: str, sprak: str, tidligere: list[Resultat]) -> GapAnalyse:
    """Gap-analysen fra samme kjøring, eller den lagrede fila fra `gap_analyse`."""
    for resultat in tidligere:
        if (par, sprak) in resultat.gap:
            return resultat.gap[(par, sprak)]
    fil = eksempelpar.svarfil(par, "gap_analyse", sprak=sprak)
    if not fil.exists():
        raise CommandError(
            f"Fant ikke den lagrede gap-analysen for par {par} ({sprak}): {fil.name}. "
            "Kjør `python manage.py lag_lagrede_svar --operasjon gap_analyse` først. "
            "Ingen kall er sendt."
        )
    return GapAnalyse.model_validate(json.loads(fil.read_text(encoding="utf-8"))["svar"])


def _nokkelordresultat(par: str) -> Nokkelordresultat:
    """Fra `nokkelord` i fasiten (Ole 2026-12-07). `nokkelord/tests/test_fasit.py` tester den mot `nokkelord.match` for A, B og C."""
    fasit = eksempelpar.hent_eksempelpar(par).fasit.nokkelord
    return Nokkelordresultat(funnet=fasit.funnet, mangler=fasit.mangler, andel=fasit.andel)


def _mangler_per_par(tidligere: list[Resultat]) -> dict[tuple[str, str], list[str]]:
    """`samle_mangler()` for A, B og C på begge språk.

    Hentes før første kall, så en manglende gap-fil ikke koster noe.
    """
    return {
        (par, sprak): samle_mangler(_hent_gap(par, sprak, tidligere), _nokkelordresultat(par))
        for par in eksempelpar.PAR_I_TESTMODUS
        for sprak in SPRAK
    }


def _gap_for_d(
    klient: KIKlient, tidligere: list[Resultat], kall: list[evaluering.Kall]
) -> tuple[evaluering.Kall, GapAnalyse]:
    """Gap-analysen for par D på norsk, bare til rapporten. Kallet legges til i `kall`."""
    cv_d, _ = eksempelpar.kildetekst("D")
    start = time.perf_counter()
    try:
        gap_d = klient.gap_analyse(cv_d, eksempelpar.hent_eksempelpar("D").annonse, "nb")
    except KIFeil as feil:
        raise _ki_feil(feil, "gap_analyse for par D (nb)", [*_alle_kall(tidligere), *kall]) from None
    gap_kall = _kall(klient, "gap_analyse", "D", "nb (bare til rapporten)", start)
    kall.append(gap_kall)
    return gap_kall, gap_d


def lag_brev(klient: KIKlient, dato: str, tidligere: list[Resultat]) -> Resultat:
    """Brevene for A, B og C i alle åtte kombinasjonene, og par D til rapporten: 26 kall (FR-6 – FR-8)."""
    mangler = _mangler_per_par(tidligere)
    filer: dict[Path, dict] = {}
    rader: list[evaluering.BrevRad] = []
    cv_kilder = {}
    kall: list[evaluering.Kall] = []

    def spor_brev(par: str, sprak: str, tone: str, svarform: str, liste: list[str]) -> evaluering.BrevRad:
        eksempel = eksempelpar.hent_eksempelpar(par)
        cv_tekst, cv_kilde = eksempelpar.kildetekst(par)
        cv_kilder[par] = cv_kilde
        innstillinger = Innstillinger(
            sprak=sprak, tone=tone, svarform=svarform, onskede_nokkelord=[]
        )
        start = time.perf_counter()
        try:
            brev = klient.brev(cv_tekst, eksempel.annonse, innstillinger, liste)
        except KIFeil as feil:
            raise _ki_feil(
                feil, f"brev for par {par} ({sprak}, {tone}, {svarform})", [*_alle_kall(tidligere), *kall]
            ) from None
        kall.append(_kall(klient, "brev", par, f"{sprak}, {tone}, {svarform}", start))
        return evaluering.BrevRad(
            kall[-1], par, sprak, tone, svarform, brev, liste, eksempel.fasit
        )

    for par in eksempelpar.PAR_I_TESTMODUS:
        for sprak, tone, svarform in product(SPRAK, TONER, SVARFORMER):
            liste = mangler[(par, sprak)]
            rad = spor_brev(par, sprak, tone, svarform, liste)
            rader.append(rad)
            filer[eksempelpar.svarfil(par, "brev", sprak=sprak, tone=tone, svarform=svarform)] = {
                "meta": {**_meta("brev", cv_kilder[par], dato), "mangler": liste},
                "svar": rad.brev.model_dump(mode="json"),
            }

    # Par D: gap-analysen og brevet lages bare til rapporten, og ingen fil skrives (NFR-3).
    gap_kall, gap_d = _gap_for_d(klient, tidligere, kall)
    brev_d = spor_brev(
        "D", "nb", "formell", "fullt_utkast", samle_mangler(gap_d, _nokkelordresultat("D"))
    )
    par_d = evaluering.ParD(gap_kall, gap_d, brev_d)
    return Resultat(
        filer, kall, evaluering.brev_del(rader, par_d), cv_kilder, gap_d=(gap_kall, gap_d)
    )


def lag_cv_forbedring(klient: KIKlient, dato: str, tidligere: list[Resultat]) -> Resultat:
    """CV-forslagene for A, B og C på begge språk, og par D til rapporten (FR-18, SM-4).

    8 kall med `--operasjon cv_forbedring`. I hele kjøringen brukes gap-analysen
    for D fra `brev`, så det blir 7 kall, og begge rapportdelene viser samme analyse.
    """
    mangler = _mangler_per_par(tidligere)
    filer: dict[Path, dict] = {}
    rader: list[evaluering.CVRad] = []
    cv_kilder = {}
    kall: list[evaluering.Kall] = []

    def spor_cv(par: str, sprak: str, liste: list[str]) -> evaluering.CVRad:
        eksempel = eksempelpar.hent_eksempelpar(par)
        cv_tekst, cv_kilde = eksempelpar.kildetekst(par)
        cv_kilder[par] = cv_kilde
        start = time.perf_counter()
        try:
            forbedringer = klient.cv_forbedring(cv_tekst, eksempel.annonse, sprak, liste)
        except KIFeil as feil:
            raise _ki_feil(
                feil, f"cv_forbedring for par {par} ({sprak})", [*_alle_kall(tidligere), *kall]
            ) from None
        kall.append(_kall(klient, "cv_forbedring", par, sprak, start))
        return evaluering.CVRad(
            kall[-1], par, sprak, forbedringer, liste, eksempel.fasit, cv_tekst
        )

    for par in eksempelpar.PAR_I_TESTMODUS:
        for sprak in SPRAK:
            liste = mangler[(par, sprak)]
            rad = spor_cv(par, sprak, liste)
            rader.append(rad)
            filer[eksempelpar.svarfil(par, "cv_forbedring", sprak=sprak)] = {
                "meta": {**_meta("cv_forbedring", cv_kilder[par], dato), "mangler": liste},
                "svar": rad.forbedringer.model_dump(mode="json"),
            }

    # Par D: gap-analysen og forslagene lages bare til rapporten, og ingen fil skrives (NFR-3).
    fra_brev = next((r.gap_d for r in tidligere if r.gap_d is not None), None)
    gap_kall, gap_d = fra_brev or _gap_for_d(klient, tidligere, kall)
    cv_d = spor_cv("D", "nb", samle_mangler(gap_d, _nokkelordresultat("D")))
    par_d = evaluering.CVParD(gap_kall, gap_d, cv_d)
    return Resultat(filer, kall, evaluering.cv_del(rader, par_d), cv_kilder)


def lag_nokkelord_forklaring(klient: KIKlient, dato: str, tidligere: list[Resultat]) -> Resultat:
    """Forklaringen av nøkkelordanalysen for A, B og C på begge språk, og par D til rapporten: 7 kall (FR-21)."""
    filer: dict[Path, dict] = {}
    rader: list[evaluering.ForklaringRad] = []
    cv_kilder = {}
    kall: list[evaluering.Kall] = []

    def spor_forklaring(par: str, sprak: str) -> evaluering.ForklaringRad:
        eksempel = eksempelpar.hent_eksempelpar(par)
        cv_tekst, cv_kilde = eksempelpar.kildetekst(par)
        cv_kilder[par] = cv_kilde
        resultat = _nokkelordresultat(par)
        start = time.perf_counter()
        try:
            forklaring = klient.nokkelord_forklaring(cv_tekst, eksempel.annonse, sprak, resultat)
        except KIFeil as feil:
            raise _ki_feil(
                feil, f"nokkelord_forklaring for par {par} ({sprak})", [*_alle_kall(tidligere), *kall]
            ) from None
        kall.append(_kall(klient, "nokkelord_forklaring", par, sprak, start))
        return evaluering.ForklaringRad(kall[-1], par, sprak, forklaring, resultat, eksempel.fasit)

    for par in eksempelpar.PAR_I_TESTMODUS:
        for sprak in SPRAK:
            rad = spor_forklaring(par, sprak)
            rader.append(rad)
            filer[eksempelpar.svarfil(par, "nokkelord_forklaring", sprak=sprak)] = {
                "meta": {
                    **_meta("nokkelord_forklaring", cv_kilder[par], dato),
                    "resultat": rad.resultat.model_dump(mode="json"),
                },
                "svar": rad.forklaring.model_dump(mode="json"),
            }

    # Par D: forklaringen lages bare til rapporten, og ingen fil skrives (NFR-3).
    rad_d = spor_forklaring("D", "nb")
    return Resultat(filer, kall, evaluering.forklaring_del(rader, rad_d), cv_kilder)


OPERASJONER: dict[str, Callable[[KIKlient, str, list[Resultat]], Resultat]] = {
    "gap_analyse": lag_gap_analyse,
    "brev": lag_brev,
    "cv_forbedring": lag_cv_forbedring,
    "nokkelord_forklaring": lag_nokkelord_forklaring,
}


def _rapportfil(dato: str) -> Path:
    """`docs/evaluering/<dato>.md`, eller `<dato>-2.md` osv. når den finnes fra før."""
    mappe = Path(settings.EVALUERING_DIR)
    fil = mappe / f"{dato}.md"
    nummer = 2
    while fil.exists():
        fil = mappe / f"{dato}-{nummer}.md"
        nummer += 1
    return fil


class Command(BaseCommand):
    help = "Lager de lagrede KI-svarene for eksempelparene og evalueringsrapporten (AD-6). Bare i KI-modus."

    def add_arguments(self, parser):
        parser.add_argument(
            "--operasjon",
            help=f"Lag bare svarene og rapportdelen for én operasjon: {', '.join(OPERASJONER)}.",
        )

    def handle(self, *args, operasjon=None, **options):
        if testmodus.er_testmodus():
            raise CommandError(
                "lag_lagrede_svar spør Claude API og kjører bare i KI-modus. Legg inn "
                "ANTHROPIC_API_KEY i app/.env og sett TESTMODUS=false."
            )
        if operasjon is not None and operasjon not in OPERASJONER:
            raise CommandError(
                f"Ukjent operasjon {operasjon!r}. Gyldige: {', '.join(OPERASJONER)}."
            )
        valgte = [operasjon] if operasjon else list(OPERASJONER)

        dato = date.today().isoformat()
        klient = ki.hent_klient()
        resultater = []
        for navn in valgte:
            self.stdout.write(f"Lager {navn} …")
            resultater.append(OPERASJONER[navn](klient, dato, list(resultater)))

        for resultat in resultater:
            for fil, innhold in resultat.filer.items():
                fil.parent.mkdir(parents=True, exist_ok=True)
                fil.write_text(
                    json.dumps(innhold, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
                )

        kall = [k for r in resultater for k in r.kall]
        cv_kilder = {par: kilde for r in resultater for par, kilde in r.cv_kilder.items()}
        rapportfil = _rapportfil(dato)
        rapportfil.parent.mkdir(parents=True, exist_ok=True)
        rapportfil.write_text(
            evaluering.rapport(
                dato,
                settings.KI_MODELL,
                ", ".join(f"{par}: `{kilde}`" for par, kilde in sorted(cv_kilder.items()))
                + " (kildefila uten kolonnemerkene, til `les_cv` finnes i story 2.1)",
                [r.rapportdel for r in resultater],
                kall,
                operasjoner=valgte,
            ),
            encoding="utf-8",
        )
        antall = sum(len(r.filer) for r in resultater)
        self.stdout.write(
            self.style.SUCCESS(f"Skrev {antall} svarfiler og rapporten {rapportfil.name}.")
        )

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

`OPERASJONER` er lista over operasjonene. Story 4.6, 5.2 og 6.1 legger til
sine her, med en funksjon som gir svarfilene, kallene og rapportdelen.

Til `les_cv` kommer i story 2.1, leses CV-teksten fra `cv_kilde.txt` eller
`cv.txt` med `eksempelpar.kildetekst()` (Ole 2026-12-07).
"""

import json
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

import ki
from ki import eksempelpar, evaluering
from ki.port import KIFeil, KIKlient
from ki.prompt import prompt_hash
from kjerne import testmodus


@dataclass
class Resultat:
    """Det en operasjon gir: innholdet i svarfilene, kallene og rapportdelen."""

    filer: dict[Path, dict]
    kall: list[evaluering.Kall]
    rapportdel: str
    cv_kilder: dict[str, str]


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


def lag_gap_analyse(klient: KIKlient, dato: str, tidligere: list[evaluering.Kall]) -> Resultat:
    """Gap-analysen for A, B og C på norsk og engelsk: 6 kall (FR-5, SM-3).

    `tidligere` er kallene fra operasjonene før denne, så feilmeldingen kan si
    hva hele kjøringen har kostet så langt (NFR-9).
    """
    filer: dict[Path, dict] = {}
    rader = []
    cv_kilder = {}
    for par in eksempelpar.PAR_I_TESTMODUS:
        eksempel = eksempelpar.hent_eksempelpar(par)
        cv_tekst, cv_kilde = eksempelpar.kildetekst(par)
        cv_kilder[par] = cv_kilde
        for sprak in ("nb", "en"):
            start = time.perf_counter()
            try:
                gap = klient.gap_analyse(cv_tekst, eksempel.annonse, sprak)
            except KIFeil as feil:
                betalt = [*tidligere, *(k for k, _, _ in rader)]
                raise CommandError(
                    f"{type(feil).__name__} i gap_analyse for par {par} ({sprak}): {feil} "
                    f"Ingen filer er skrevet. {evaluering.oppsummer_kostnad(betalt)}"
                ) from None
            inn, ut = _tokenbruk(klient)
            kall = evaluering.Kall(
                "gap_analyse", par, sprak, time.perf_counter() - start, inn, ut,
                modell=settings.KI_MODELL,
            )
            filer[eksempelpar.svarfil(par, "gap_analyse", sprak=sprak)] = {
                "meta": _meta("gap_analyse", cv_kilde, dato),
                "svar": gap.model_dump(mode="json"),
            }
            rader.append((kall, gap, evaluering.sammenlign_gap(eksempel.fasit, gap)))
    return Resultat(filer, [k for k, _, _ in rader], evaluering.gap_del(rader), cv_kilder)


OPERASJONER: dict[str, Callable[[KIKlient, str, list[evaluering.Kall]], Resultat]] = {
    "gap_analyse": lag_gap_analyse,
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
            tidligere = [k for r in resultater for k in r.kall]
            resultater.append(OPERASJONER[navn](klient, dato, tidligere))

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
            ),
            encoding="utf-8",
        )
        antall = sum(len(r.filer) for r in resultater)
        self.stdout.write(
            self.style.SUCCESS(f"Skrev {antall} svarfiler og rapporten {rapportfil.name}.")
        )

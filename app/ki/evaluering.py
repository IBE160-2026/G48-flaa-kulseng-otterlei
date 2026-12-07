"""Evalueringen av KI-svarene mot fasiten (FR-5, NFR-9, NFR-11, SM-3, AD-6, AD-17).

`lag_lagrede_svar` bruker funksjonene her til å skrive evalueringsrapporten.
Modulen leser og skriver ingen filer, så alt kan testes uten API og disk.

- `sammenlign_gap(fasit, gap)` måler en gap-analyse mot fasiten.
- `kostnad_usd(modell, inn, ut)` regner ut prisen på ett kall.
- `rapport(...)` setter sammen rapporten i Markdown.

Et fasitkrav er funnet når `krav` eller et av `alias` står som hele ord i
`krav`-feltet til et av kravene i svaret, uansett store og små bokstaver
(«Git» treffer ikke «GitHub»). Typografiske apostrofer regnes som `'`.
Begrunnelsene søkes ikke i (AD-17).

Et krav fra `krav_mangler` er merket som matcher hvis ett av kravene som
treffer, har status «matcher». Da fanges også et svar der samme krav står to
ganger med ulik status. For krav fra `krav_matcher` brukes det første treffet.
"""

import re
from dataclasses import dataclass, field

from ki.eksempelpar import Fasit, FasitKrav
from ki.modeller import GapAnalyse, Krav

# Pris i USD per million tokens (inn, ut) per modell. Tenkingen betales som
# tokens ut (AD-4, issue #39). Sjekket i Claude API-referansen (prisliste fra
# 2026-11-03) 2026-12-07. En modell som ikke står her, gir ukjent kostnad («–»).
PRISER_USD_PER_MTOK = {"claude-opus-5-5": (4.00, 20.00)}
PRISER_SJEKKET = "2026-12-07"


def kostnad_usd(modell: str, tokens_inn: int, tokens_ut: int) -> float | None:
    """Prisen på ett kall i USD, eller `None` når prisen for modellen ikke er kjent (NFR-9)."""
    if modell not in PRISER_USD_PER_MTOK:
        return None
    inn, ut = PRISER_USD_PER_MTOK[modell]
    return (tokens_inn * inn + tokens_ut * ut) / 1_000_000


def _ensartet(tekst: str) -> str:
    return tekst.replace("\u2019", "'").replace("\u2018", "'").casefold()


def _treffer(ord: str, navn: str) -> bool:
    """Sann når `ord` står som hele ord i `navn`."""
    return re.search(rf"(?<!\w){re.escape(_ensartet(ord))}(?!\w)", _ensartet(navn)) is not None


def alle_treff(fasitkrav: FasitKrav, gap: GapAnalyse) -> list[Krav]:
    """Kravene i svaret der fasitkravet eller et alias står som hele ord i `krav`."""
    ord = [fasitkrav.krav, *fasitkrav.alias]
    return [krav for krav in gap.krav if any(_treffer(o, krav.krav) for o in ord)]


def finn_krav(fasitkrav: FasitKrav, gap: GapAnalyse) -> Krav | None:
    """Det første kravet i svaret som treffer fasitkravet, eller `None`."""
    treff = alle_treff(fasitkrav, gap)
    return treff[0] if treff else None


@dataclass
class GapResultat:
    """Gap-analysen for ett par og ett språk, målt mot fasiten (SM-3)."""

    mangler_merket_matcher: list[str] = field(default_factory=list)
    matcher_merket_mangler: list[str] = field(default_factory=list)
    ikke_funnet: list[str] = field(default_factory=list)
    # Krav fra `krav_mangler` som ikke står i svaret. De er også i `ikke_funnet`.
    mangler_utelatt: list[str] = field(default_factory=list)


def sammenlign_gap(fasit: Fasit, gap: GapAnalyse) -> GapResultat:
    """Sammenligner gap-analysen med `krav_matcher` og `krav_mangler` i fasiten."""
    resultat = GapResultat()
    for fasitkrav in fasit.krav_matcher:
        krav = finn_krav(fasitkrav, gap)
        if krav is None:
            resultat.ikke_funnet.append(fasitkrav.krav)
        elif krav.status == "mangler":
            resultat.matcher_merket_mangler.append(fasitkrav.krav)
    for fasitkrav in fasit.krav_mangler:
        treff = alle_treff(fasitkrav, gap)
        if not treff:
            resultat.ikke_funnet.append(fasitkrav.krav)
            resultat.mangler_utelatt.append(fasitkrav.krav)
        elif any(k.status == "matcher" for k in treff):
            resultat.mangler_merket_matcher.append(fasitkrav.krav)
    return resultat


@dataclass(frozen=True)
class Kall:
    """Ett kall mot Claude API i kjøringen. Tokens er `None` når de ikke er kjent."""

    operasjon: str
    par: str
    innstillinger: str
    sekunder: float
    tokens_inn: int | None
    tokens_ut: int | None
    modell: str = "claude-opus-5-5"

    @property
    def kostnad(self) -> float | None:
        if self.tokens_inn is None or self.tokens_ut is None:
            return None
        return kostnad_usd(self.modell, self.tokens_inn, self.tokens_ut)


def _tall(verdi: int | None) -> str:
    return "–" if verdi is None else f"{verdi:,}".replace(",", " ")


def _desimal(verdi: float, desimaler: int) -> str:
    """Med desimalkomma, som resten av dokumentasjonen."""
    return f"{verdi:.{desimaler}f}".replace(".", ",")


def _usd(verdi: float | None) -> str:
    return "–" if verdi is None else _desimal(verdi, 4)


def oppsummer_kostnad(kall: list[Kall]) -> str:
    """Antall kall, tokens og kostnad, til feilmeldingen når kjøringen stopper (NFR-9)."""
    inn = sum(k.tokens_inn or 0 for k in kall)
    ut = sum(k.tokens_ut or 0 for k in kall)
    kost = sum(k.kostnad or 0.0 for k in kall)
    return f"{len(kall)} kall var allerede betalt: {_tall(inn)} tokens inn, {_tall(ut)} ut, {_usd(kost)} USD."


def _liste(navn: list[str]) -> str:
    return ", ".join(navn) if navn else "–"


def gap_del(rader: list[tuple[Kall, GapAnalyse, GapResultat]]) -> str:
    """Rapportdelen for gap-analysen: én rad per par og språk, og kravene i svaret."""
    feil = sum(len(r.mangler_merket_matcher) for _, _, r in rader)
    utelatt = sum(len(r.mangler_utelatt) for _, _, r in rader)
    ok = feil == 0 and utelatt == 0
    linjer = [
        "## Gap-analyse",
        "",
        f"**Krav som mangler, men er merket som matcher: {feil}** (må være 0). "
        f"**Krav som mangler, men ikke står i svaret: {utelatt}** (bør være 0, sjekk om fasiten mangler et alias). "
        f"{'OK' if ok else 'IKKE OK – se tabellen, rett prompten eller fasiten og kjør på nytt'}.",
        "",
        "| Par | Språk | Mangler, men merket som matcher | Matcher, men merket som mangler "
        "| Fasitkrav som ikke står i svaret | Svartid (s) | Tokens inn | Tokens ut | Kostnad (USD) |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for kall, _, r in rader:
        linjer.append(
            f"| {kall.par} | {kall.innstillinger} | {_liste(r.mangler_merket_matcher)} "
            f"| {_liste(r.matcher_merket_mangler)} | {_liste(r.ikke_funnet)} "
            f"| {_desimal(kall.sekunder, 1)} | {_tall(kall.tokens_inn)} | {_tall(kall.tokens_ut)} "
            f"| {_usd(kall.kostnad)} |"
        )
    linjer += ["", "### Kravene i svarene", ""]
    for kall, gap, _ in rader:
        krav = "; ".join(f"{k.krav} ({k.status})" for k in gap.krav)
        linjer.append(f"- **{kall.par}, {kall.innstillinger}:** {krav}")
    return "\n".join(linjer)


def kostnadsdel(kall: list[Kall]) -> str:
    """Kostnaden per operasjon og for hele kjøringen (NFR-9, issue #39)."""
    linjer = [
        "## Kostnad",
        "",
        _prislinje(kall),
        "",
        "| Operasjon | Kall | Tokens inn | Tokens ut | Kostnad (USD) |",
        "|---|---|---|---|---|",
    ]

    def rad(navn: str, utvalg: list[Kall]) -> str:
        tokens_kjent = all(k.tokens_inn is not None and k.tokens_ut is not None for k in utvalg)
        inn = sum(k.tokens_inn or 0 for k in utvalg) if tokens_kjent else None
        ut = sum(k.tokens_ut or 0 for k in utvalg) if tokens_kjent else None
        kost = (
            sum(k.kostnad or 0.0 for k in utvalg)
            if all(k.kostnad is not None for k in utvalg)
            else None
        )
        return f"| {navn} | {len(utvalg)} | {_tall(inn)} | {_tall(ut)} | {_usd(kost)} |"

    for operasjon in dict.fromkeys(k.operasjon for k in kall):
        linjer.append(rad(operasjon, [k for k in kall if k.operasjon == operasjon]))
    linjer.append(rad("**Totalt**", kall))
    return "\n".join(linjer)


def _prislinje(kall: list[Kall]) -> str:
    modeller = list(dict.fromkeys(k.modell for k in kall))
    deler = []
    for modell in modeller:
        if modell in PRISER_USD_PER_MTOK:
            inn, ut = PRISER_USD_PER_MTOK[modell]
            deler.append(
                f"`{modell}`: {_desimal(inn, 2)} USD per million tokens inn og {_desimal(ut, 2)} USD ut"
            )
        else:
            deler.append(f"`{modell}`: prisen er ikke kjent, så kostnaden står som «–»")
    return (
        f"Pris ({'; '.join(deler)}), sjekket {PRISER_SJEKKET}. Tenkingen er med i tokens ut."
    )


def rapport(dato: str, modell: str, cv_kilde: str, deler: list[str], kall: list[Kall]) -> str:
    """Hele evalueringsrapporten i Markdown (NFR-11, AD-6)."""
    hode = [
        f"# Evaluering {dato}",
        "",
        "Laget av `python manage.py lag_lagrede_svar` (AD-6, NFR-11). Ikke rediger tallene for hånd.",
        "",
        f"- **Modell:** `{modell}`",
        f"- **Operasjoner:** {', '.join(dict.fromkeys(k.operasjon for k in kall))}",
        f"- **CV-tekst:** {cv_kilde}",
        "",
        "Et fasitkrav er funnet når `krav` eller et av `alias` i fasiten står som hele ord i navnet "
        "på et krav i svaret, uansett store og små bokstaver. Begrunnelsene søkes ikke i.",
    ]
    return "\n\n".join(["\n".join(hode), *deler, kostnadsdel(kall)]) + "\n"

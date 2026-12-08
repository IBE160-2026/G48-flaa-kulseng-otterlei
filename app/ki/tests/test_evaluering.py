"""FR-5, NFR-9, NFR-11, SM-3, AD-17: evalueringen av gap-analysen mot fasiten.

Ren logikk uten filer og nettverk.
"""

import pytest

from ki import evaluering
from ki.eksempelpar import FasitKrav
from ki.evaluering import Kall, finn_krav, kostnad_usd, sammenlign_gap
from ki.modeller import GapAnalyse


def gap(*krav: tuple[str, str, str]) -> GapAnalyse:
    return GapAnalyse.model_validate(
        {"krav": [{"krav": k, "status": s, "begrunnelse": b} for k, s, b in krav]}
    )


class FalskFasit:
    """Bare de to feltene `sammenlign_gap` leser."""

    def __init__(self, matcher, mangler):
        self.krav_matcher = matcher
        self.krav_mangler = mangler


SQL = FasitKrav(krav="SQL", alias=["databasespørringer"])
FORERKORT = FasitKrav(krav="Førerkort klasse B", alias=["førerkort", "driver's license"])
PYTHON = FasitKrav(krav="Python")


def test_krav_finnes_uansett_store_og_sma_bokstaver():
    assert finn_krav(SQL, gap(("Kunnskap i sql", "mangler", "Ikke nevnt."))).krav == "Kunnskap i sql"


def test_krav_finnes_via_alias_ogsa_pa_engelsk():
    svar = gap(("Python", "matcher", "«Python»"), ("Driver's license class B", "mangler", "Not mentioned."))
    assert finn_krav(FORERKORT, svar).krav == "Driver's license class B"


def test_krav_ma_sta_som_hele_ord():
    assert finn_krav(FasitKrav(krav="Git"), gap(("GitHub", "matcher", "«GitHub»"))) is None
    assert finn_krav(SQL, gap(("NoSQL", "matcher", "«MongoDB»"))) is None
    assert finn_krav(FasitKrav(krav="Git"), gap(("Git og GitHub", "matcher", "«Git»"))) is not None


def test_typografisk_apostrof_regnes_som_vanlig():
    svar = gap(("Driver\u2019s license class B", "mangler", "Not mentioned."))
    assert finn_krav(FORERKORT, svar) is not None


def test_begrunnelsen_sokes_ikke_i():
    svar = gap(("Databaser", "mangler", "CV-en nevner ikke SQL."))
    assert finn_krav(SQL, svar) is None


def test_forste_krav_som_treffer_gir_statusen():
    svar = gap(("SQL", "mangler", "Ikke nevnt."), ("SQL-rapporter", "matcher", "«SQL»"))
    assert finn_krav(SQL, svar).status == "mangler"


def test_manglende_krav_som_ogsa_star_som_matcher_blir_fanget():
    fasit = FalskFasit(matcher=[], mangler=[SQL])
    svar = gap(("SQL", "mangler", "Ikke nevnt."), ("SQL-rapporter", "matcher", "«SQL»"))
    assert sammenlign_gap(fasit, svar).mangler_merket_matcher == ["SQL"]


def test_utelatt_manglende_krav_gir_ikke_ok():
    fasit = FalskFasit(matcher=[PYTHON], mangler=[SQL])
    svar = gap(("Python", "matcher", "«Python»"))
    resultat = sammenlign_gap(fasit, svar)
    assert resultat.mangler_utelatt == ["SQL"]
    kall = Kall("gap_analyse", "A", "nb", 2.5, 1000, 500)
    del_ = evaluering.gap_del([(kall, svar, resultat)])
    assert "Krav som mangler, men ikke står i svaret: 1" in del_
    assert "IKKE OK" in del_


def test_sammenligning_skiller_de_tre_feiltypene():
    fasit = FalskFasit(matcher=[PYTHON, FasitKrav(krav="Git")], mangler=[SQL, FORERKORT])
    svar = gap(
        ("Python", "mangler", "Ikke nevnt."),
        ("SQL", "matcher", "«SQL»"),
        ("Førerkort klasse B", "mangler", "Ikke nevnt."),
    )
    resultat = sammenlign_gap(fasit, svar)
    assert resultat.mangler_merket_matcher == ["SQL"]
    assert resultat.matcher_merket_mangler == ["Python"]
    assert resultat.ikke_funnet == ["Git"]


def test_riktig_svar_gir_ingen_feil():
    fasit = FalskFasit(matcher=[PYTHON], mangler=[SQL])
    resultat = sammenlign_gap(fasit, gap(("Python", "matcher", "«Python»"), ("SQL", "mangler", "Nei.")))
    assert resultat == evaluering.GapResultat()


def test_kostnaden_regnes_ut_fra_prisen_per_million_tokens():
    inn, ut = evaluering.PRISER_USD_PER_MTOK["claude-opus-5-5"]
    assert kostnad_usd("claude-opus-5-5", 1_000_000, 0) == pytest.approx(inn)
    assert kostnad_usd("claude-opus-5-5", 0, 1_000_000) == pytest.approx(ut)
    assert kostnad_usd("claude-opus-5-5", 2000, 1000) == pytest.approx(0.008 + 0.02)


def test_ukjent_modell_gir_ukjent_kostnad_i_rapporten():
    assert kostnad_usd("claude-ukjent", 1000, 1000) is None
    kall = [Kall("gap_analyse", "A", "nb", 1.0, 1000, 500, modell="claude-ukjent")]
    tekst = evaluering.rapport("2026-12-07", "claude-ukjent", "test", [], kall)
    assert "| gap_analyse | 1 | 1 000 | 500 | – |" in tekst
    assert "prisen er ikke kjent" in tekst


def test_kall_uten_tokenbruk_har_ukjent_kostnad():
    assert Kall("gap_analyse", "A", "nb", 1.0, None, None).kostnad is None


def test_rapporten_sier_ikke_ok_nar_et_manglende_krav_er_merket_som_matcher():
    fasit = FalskFasit(matcher=[], mangler=[SQL])
    svar = gap(("SQL", "matcher", "«SQL»"))
    kall = Kall("gap_analyse", "A", "nb", 2.5, 1000, 500)
    del_ = evaluering.gap_del([(kall, svar, sammenlign_gap(fasit, svar))])
    assert "Krav som mangler, men er merket som matcher: 1" in del_
    assert "IKKE OK" in del_
    assert "SQL (matcher)" in del_
    assert "| A | nb | SQL | – | – | 2,5 | 1 000 | 500 | 0,0140 |" in del_


def test_tabellraden_har_hver_feiltype_i_sin_kolonne():
    fasit = FalskFasit(matcher=[PYTHON, FasitKrav(krav="Git")], mangler=[SQL])
    svar = gap(("Python", "mangler", "Ikke nevnt."), ("SQL", "mangler", "Ikke nevnt."))
    kall = Kall("gap_analyse", "B", "en", 3.0, None, None)
    del_ = evaluering.gap_del([(kall, svar, sammenlign_gap(fasit, svar))])
    assert "| B | en | – | Python | Git | 3,0 | – | – | – |" in del_
    assert "OK." in del_ and "IKKE OK" not in del_


def test_rapporten_har_kostnad_per_operasjon_og_totalt():
    kall = [
        Kall("gap_analyse", "A", "nb", 2.0, 1000, 500),
        Kall("gap_analyse", "A", "en", 2.0, 1000, 500),
    ]
    tekst = evaluering.rapport("2026-12-07", "claude-opus-5-5", "test", ["## Gap-analyse"], kall)
    assert "| gap_analyse | 2 | 2 000 | 1 000 | 0,0280 |" in tekst
    assert "| **Totalt** | 2 | 2 000 | 1 000 | 0,0280 |" in tekst
    assert evaluering.PRISER_SJEKKET in tekst

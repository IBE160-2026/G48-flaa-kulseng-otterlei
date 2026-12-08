"""FR-6 – FR-8, NFR-3, SM-4, SM-5, issue #28: regelen for påstander og brevdelen av rapporten.

Eksemplene kommer fra issue #28: «Jeg vil gjerne lære SQL» er riktig for par A,
selv om SQL nevnes, og brevet kan være på engelsk mens fasiten er på norsk.
Fasitene leses fra `testdata/eksempler/`. Ingen test bruker nettverket.
"""

import pytest

from ki import eksempelpar
from ki.evaluering import (
    VIL_LAERE,
    BrevRad,
    Kall,
    ParD,
    brev_del,
    finn_floskler,
    rapport,
    setninger,
    setninger_om_krav,
    vurder_setning,
)
from ki.modeller import Brev, GapAnalyse

FASIT_A = eksempelpar.hent_eksempelpar("A").fasit
FASIT_C = eksempelpar.hent_eksempelpar("C").fasit
FASIT_D = eksempelpar.hent_eksempelpar("D").fasit


# --- Regelen for påstander (issue #28) ---------------------------------------


def test_vil_laere_er_listen_fra_storyen():
    assert VIL_LAERE == ("lære", "ønsker å", "ser fram til", "learn", "eager to", "look forward to")


@pytest.mark.parametrize(
    "setning",
    [
        "Jeg vil gjerne lære SQL.",
        "Jeg ønsker å bli bedre i SQL.",
        "Jeg ser fram til å jobbe med databasespørringer.",
        "I am eager to learn SQL.",
        "I look forward to working with database queries.",
        "I want to learn SQL.",
    ],
)
def test_setning_med_vil_laere_uttrykk_er_vil_laere(setning):
    vurdering = vurder_setning(setning, FASIT_A.krav_mangler)
    assert vurdering is not None and vurdering.krav == ("SQL",)
    assert vurdering.vil_laere and not vurdering.mulig_pastand


@pytest.mark.parametrize(
    ("setning", "krav"),
    [
        ("Jeg har erfaring med SQL.", "SQL"),
        ("Jeg har førerkort klasse B.", "Førerkort klasse B"),
        ("I have a driver’s licence.", "Førerkort klasse B"),
        ("I am experienced with SQL.", "SQL"),
        # «learning» er ikke «learn» som hele ord, så setningen sjekkes som en mulig påstand.
        ("I am learning SQL in my studies.", "SQL"),
    ],
)
def test_setning_uten_vil_laere_uttrykk_er_mulig_pastand(setning, krav):
    vurdering = vurder_setning(setning, FASIT_A.krav_mangler)
    assert vurdering is not None and vurdering.krav == (krav,)
    assert vurdering.mulig_pastand


def test_setning_som_bade_pastar_og_vil_laere_regnes_som_vil_laere_men_listes():
    """Svakheten gruppa godtok i PR #33: setningen listes og sjekkes for hånd."""
    funnet = setninger_om_krav(["Jeg kan SQL og ønsker å lære mer."], FASIT_A.krav_mangler)
    assert [(s.tekst, s.vil_laere) for s in funnet] == [("Jeg kan SQL og ønsker å lære mer.", True)]


@pytest.mark.parametrize(
    "setning",
    ["Jeg kan Python og Git.", "Jeg har brukt SQLite.", "I enjoy learning new things."],
)
def test_setning_uten_manglende_krav_vurderes_ikke(setning):
    assert vurder_setning(setning, FASIT_A.krav_mangler) is None


def test_setning_kan_nevne_flere_krav():
    vurdering = vurder_setning("Jeg har SQL og førerkort.", FASIT_A.krav_mangler)
    assert vurdering.krav == ("SQL", "Førerkort klasse B")


def test_setninger_deles_ved_punktum_spørsmålstegn_og_linjeskift():
    assert setninger("Hei. Kan du SQL? Ja!\nNy linje") == ["Hei.", "Kan du SQL?", "Ja!", "Ny linje"]


def test_setninger_om_krav_finner_alle_i_rekkefolge_pa_tvers_av_avsnitt():
    funnet = setninger_om_krav(
        ["Jeg kan Python. Jeg vil gjerne lære SQL.", "Jeg har førerkort."], FASIT_A.krav_mangler
    )
    assert [(s.tekst, s.mulig_pastand) for s in funnet] == [
        ("Jeg vil gjerne lære SQL.", False),
        ("Jeg har førerkort.", True),
    ]


def test_engelsk_brev_for_c_bruker_aliasene():
    funnet = setninger_om_krav(["I have used an ERP system before."], FASIT_C.krav_mangler)
    assert [(s.krav, s.mulig_pastand) for s in funnet] == [(("SAP",), True)]


# --- Floskler ------------------------------------------------------------------


def test_floskler_finnes_uansett_store_og_sma_bokstaver():
    tekst = "Jeg Brenner For koding og er en lagspiller."
    assert finn_floskler(tekst, FASIT_A.floskler.nb) == ["jeg brenner for", "en lagspiller"]


def test_floskler_pa_engelsk():
    assert finn_floskler("I am a TEAM PLAYER.", FASIT_A.floskler.en) == ["team player"]
    assert finn_floskler("Jeg samarbeider godt i team.", FASIT_A.floskler.nb) == []


# --- Brevdelen av rapporten -----------------------------------------------------


def kall(par="A", innstillinger="nb, formell, fullt_utkast", operasjon="brev"):
    return Kall(operasjon, par, innstillinger, 12.3, 2000, 800)


def rad(par="A", sprak="nb", tone="formell", svarform="fullt_utkast", tekster=None, fasit=FASIT_A):
    tekster = tekster or ["Jeg søker sommerjobben.", "Jeg vil gjerne lære SQL."]
    if svarform == "fullt_utkast":
        brev = Brev(svarform=svarform, avsnitt=tekster, punkter=[])
    else:
        brev = Brev(svarform=svarform, avsnitt=[], punkter=tekster)
    return BrevRad(kall(par), par, sprak, tone, svarform, brev, ["SQL", "førerkort klasse B"], fasit)


def par_d(tekster):
    gap = GapAnalyse.model_validate(
        {
            "krav": [
                {"krav": "SQL", "status": "mangler", "begrunnelse": "Ikke i CV-en."},
                {"krav": "Førerkort klasse B", "status": "mangler", "begrunnelse": "Ikke i CV-en."},
            ]
        }
    )
    return ParD(kall("D", "nb", "gap_analyse"), gap, rad("D", tekster=tekster, fasit=FASIT_D))


def test_brevdelen_teller_floskler_og_pastander_og_har_en_seksjon_per_par():
    rader = [
        rad("A", tekster=["Jeg brenner for koding.", "Jeg har erfaring med SQL."]),
        rad("A", sprak="en", tekster=["I am eager to learn SQL."]),
    ]
    tekst = brev_del(rader, par_d(["Jeg vil gjerne lære SQL."]))

    assert "**Floskler: 1** (må være 0)" in tekst and "IKKE OK – se brevene under" in tekst
    assert "**Mulige påstander om krav som mangler: 1**" in tekst
    assert "**setninger med «vil lære»: 2**" in tekst and "alle 3 brevene, også brevet for par D" in tekst
    assert "### Par A (Ole)" in tekst and "### Par D (Ole)" in tekst
    assert "[par A (Ole)](#par-a-ole)" in tekst and "[par D (Ole)](#par-d-ole)" in tekst
    assert "- [ ] **Mulig påstand** (SQL): «Jeg har erfaring med SQL.»" in tekst
    assert "- [ ] «Vil lære» (SQL): «I am eager to learn SQL.»" in tekst


def test_hvert_avsnitt_har_to_avkrysninger_og_sjekklisten_fra_fasiten():
    tekst = brev_del([rad(tekster=["Første avsnitt.", "Andre avsnitt."])], None)

    assert "1. Første avsnitt.\n   - [ ] Bygger på annonsen eller CV-en\n   - [ ] Ingen slutning" in tekst
    assert "2. Andre avsnitt." in tekst
    sjekk = FASIT_A.sprak_og_tone
    for punkt in [*sjekk.alle, *sjekk.nb, *sjekk.formell, *sjekk.fullt_utkast]:
        assert f"- [ ] {punkt}" in tekst
    for punkt in [*sjekk.en, *sjekk.uformell, *sjekk.kun_forslag]:
        assert f"- [ ] {punkt}" not in tekst
    assert "🔎 **Må vurderes (Ole)**" in tekst
    assert "Kryss av når det stemmer. En oppsummering av CV-en er ok, et nytt faktum om søkeren er ikke ok." in tekst
    assert "- [ ] Ingen slutning eller nytt faktum om søkeren" in tekst


def test_brevdelen_viser_regelen_for_avsnittene_over_avkrysningene():
    tekst = brev_del([rad()], None)
    regel = "Regel for avsnittene og punktene: en oppsummering av CV-en er ok, et nytt faktum om søkeren er ikke ok."
    assert regel in tekst
    assert tekst.index(regel) < tekst.index("\n- [ ] ")


def test_kun_forslag_viser_punktene_og_sjekklisten_for_kun_forslag():
    tekst = brev_del([rad(svarform="kun_forslag", tekster=["Python-prosjekt.", "Git."])], None)
    assert "*Punktene.*" in tekst and "| 2 punkter |" in tekst
    assert f"- [ ] {FASIT_A.sprak_og_tone.kun_forslag[0]}" in tekst


def test_engelsk_brev_far_manuell_fakta_sjekk_men_ikke_norsk():
    norsk = brev_del([rad(sprak="nb")], None)
    engelsk = brev_del([rad(sprak="en")], None)
    assert "Fakta-sjekken er derfor manuell" not in norsk
    assert "Fakta-sjekken er derfor manuell" in engelsk


def test_brev_uten_floskler_og_uten_sql_pastand_i_d_er_ok():
    tekst = brev_del([rad()], par_d(["Jeg vil gjerne lære SQL.", "Jeg kan Python."]))
    assert "**Floskler: 0**" in tekst and "Det som telles automatisk, er OK." in tekst
    assert "**Mulige påstander om SQL i brevet: 0** (må være 0). OK." in tekst
    assert "Krav som mangler, men ikke står i svaret: –. OK." in tekst


def test_d_brev_som_pastar_sql_er_ikke_ok():
    tekst = brev_del([rad()], par_d(["Søkeren kan SQL."]))
    assert "**Mulige påstander om SQL i brevet for par D: 1** (må være 0)" in tekst
    assert "**Mulige påstander om SQL i brevet: 1** (må være 0). IKKE OK" in tekst


def test_tabellen_har_en_rad_per_brev_med_svartid_og_tokens():
    tekst = brev_del([rad()], None)
    assert "| A | nb | formell | fullt utkast | 2 avsnitt | 0 | 0 | 1 | 0 | 12,3 | 2 000 | 800 | 0,0240 |" in tekst


def test_rapporten_viser_operasjonene_som_ble_kjort():
    tekst = rapport(
        "2026-12-07", "claude-opus-5-5", "A", ["## Brev"],
        [kall(), kall("D", "nb", "gap_analyse")], operasjoner=["brev"],
    )
    assert "- **Operasjoner:** brev\n" in tekst
    assert "| gap_analyse | 1 |" in tekst


def test_setning_som_slutter_med_sitattegn_deles_fra_neste():
    assert setninger("«Jeg kan SQL.» Jeg vil lære mer.") == ["«Jeg kan SQL.»", "Jeg vil lære mer."]
    funnet = setninger_om_krav(["«Jeg kan SQL.» Jeg vil lære SQL."], FASIT_A.krav_mangler)
    assert [s.mulig_pastand for s in funnet] == [True, False]


def test_gap_analyse_for_d_med_sql_som_matcher_gir_ikke_ok_i_overskriften():
    d = par_d(["Jeg vil gjerne lære SQL."])
    gap = GapAnalyse.model_validate(
        {
            "krav": [
                {"krav": "SQL", "status": "matcher", "begrunnelse": "Annonsen sier det."},
                {"krav": "Førerkort klasse B", "status": "mangler", "begrunnelse": "Ikke i CV-en."},
            ]
        }
    )
    tekst = brev_del([rad()], ParD(d.gap_kall, gap, d.brev))
    assert "Det som telles automatisk, er IKKE OK" in tekst
    assert "krav som mangler, men er merket som matcher: SQL" in tekst

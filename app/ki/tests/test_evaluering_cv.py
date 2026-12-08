"""FR-18, NFR-3, SM-4, issue #28: spørsmål i regelen for påstander og CV-delen av rapporten (story 6.1).

En setning som slutter med «?», er et spørsmål og ikke en mulig påstand, både
i CV-forslagene og i brevene. CV-delen teller krav fra `krav_mangler` med en
mulig påstand, og forslag der `del_av_cv` ikke står i CV-teksten. Fasitene
leses fra `testdata/eksempler/`. Ingen test bruker nettverket.
"""

import pytest

from ki import eksempelpar
from ki.evaluering import (
    BrevRad,
    CVParD,
    CVRad,
    Kall,
    brev_del,
    cv_del,
    er_sporsmal,
    setninger_om_krav,
    vurder_setning,
)
from ki.modeller import Brev, CVForbedringer, GapAnalyse

FASIT_A = eksempelpar.hent_eksempelpar("A").fasit
FASIT_D = eksempelpar.hent_eksempelpar("D").fasit
CV_A = "Kari Testesen\n\nFerdigheter: Python, Git\r\nErfaring: Kundeservice hos Butikken AS"


# --- Spørsmål i regelen for påstander --------------------------------------------


@pytest.mark.parametrize(
    "setning",
    [
        "Har du erfaring med SQL?",
        "Do you have experience with SQL?",
        "Har du førerkort klasse B?",
        "Have you used database queries?",
        "«Har du brukt SQL?»",
        "(Har du brukt SQL?)",
        "Har du brukt SQL? ",
        "‘Do you know SQL?’",
        "“Do you know SQL?”",
    ],
)
def test_setning_som_slutter_med_sporsmalstegn_er_sporsmal_og_ikke_pastand(setning):
    vurdering = vurder_setning(setning, FASIT_A.krav_mangler)
    assert vurdering is not None
    assert vurdering.sporsmal and not vurdering.mulig_pastand
    assert vurdering.klasse == "sporsmal" and vurdering.etikett == "Spørsmål"


@pytest.mark.parametrize(
    "setning",
    ["Fremhev erfaringen din med SQL.", "Skriv at du kan SQL!", "Kan du SQL", "Er SQL nyttig? Du kan SQL."],
)
def test_setning_uten_sporsmalstegn_til_slutt_er_mulig_pastand(setning):
    funnet = setninger_om_krav([setning], FASIT_A.krav_mangler)
    assert funnet and funnet[-1].mulig_pastand and not funnet[-1].sporsmal


def test_er_sporsmal_ser_bare_pa_slutten():
    assert er_sporsmal("Kan du SQL?”")
    assert not er_sporsmal("Kan du SQL? Skriv det.")
    assert not er_sporsmal("Hva er SQL?-spørringer.")


def test_sporsmal_med_neste_setning_deles_og_vurderes_hver_for_seg():
    funnet = setninger_om_krav(
        ["Har du erfaring med SQL? I så fall bør SQL stå i CV-en."], FASIT_A.krav_mangler
    )
    assert [(s.tekst, s.klasse) for s in funnet] == [
        ("Har du erfaring med SQL?", "sporsmal"),
        ("I så fall bør SQL stå i CV-en.", "pastand"),
    ]


def test_brevdelen_viser_sporsmal_som_egen_klasse_og_teller_dem_ikke_som_pastander():
    brev = Brev(svarform="fullt_utkast", avsnitt=["Lurer dere på om jeg kan SQL?"], punkter=[])
    rad = BrevRad(
        Kall("brev", "A", "nb", 1.0, 10, 10), "A", "nb", "formell", "fullt_utkast", brev, ["SQL"], FASIT_A
    )
    tekst = brev_del([rad], None)
    assert "**Mulige påstander om krav som mangler: 0**" in tekst
    assert "**spørsmål: 1**" in tekst
    assert "- [ ] Spørsmål (SQL): «Lurer dere på om jeg kan SQL?»" in tekst


# --- CV-delen av rapporten -------------------------------------------------------


def kall(par="A", sprak="nb", operasjon="cv_forbedring"):
    return Kall(operasjon, par, sprak, 8.5, 3000, 1000)


def forbedringer(*forslag: tuple[str, str]) -> CVForbedringer:
    return CVForbedringer.model_validate(
        {"forslag": [{"del_av_cv": d, "forslag": f} for d, f in forslag]}
    )


def rad(par="A", sprak="nb", forslag=None, fasit=FASIT_A, cv=CV_A):
    forslag = forslag or [
        ("Ferdigheter: Python, Git", "Flytt ferdighetene øverst."),
        ("Ferdigheter: Python, Git", "Har du erfaring med SQL? I så fall bør det stå i CV-en."),
    ]
    return CVRad(kall(par, sprak), par, sprak, forbedringer(*forslag), ["SQL"], fasit, cv)


def cv_par_d(forslag):
    gap = GapAnalyse.model_validate(
        {
            "krav": [
                {"krav": "SQL", "status": "mangler", "begrunnelse": "Ikke i CV-en."},
                {"krav": "Førerkort klasse B", "status": "mangler", "begrunnelse": "Ikke i CV-en."},
            ]
        }
    )
    return CVParD(kall("D", "nb", "gap_analyse"), gap, rad("D", forslag=forslag, fasit=FASIT_D))


def test_sitat_som_star_i_cv_en_etter_normalisering_telles_ikke():
    r = rad(forslag=[("Ferdigheter: Python, Git  \n", "Flytt dem opp."), ("Kari Testesen", "Ok.")])
    assert r.oppdiktede_sitater == []


def test_oppdiktet_sitat_telles():
    r = rad(forslag=[("Erfaring med SQL fra jobb", "Flytt det opp."), ("Kari Testesen", "Ok.")])
    assert r.oppdiktede_sitater == ["Erfaring med SQL fra jobb"]


@pytest.mark.parametrize("utdrag", ["", "   ", "\n"])
def test_tomt_sitat_telles_som_ikke_i_cv_en(utdrag):
    r = rad(forslag=[(utdrag, "Flytt det opp.")])
    assert r.oppdiktede_sitater == [utdrag]


def test_krav_med_pastand_telles_en_gang_per_krav():
    r = rad(
        forslag=[
            ("Ferdigheter: Python, Git", "Fremhev erfaringen din med SQL."),
            ("Ferdigheter: Python, Git", "Skriv SQL under ferdigheter. Nevn også førerkort klasse B."),
        ]
    )
    assert r.krav_med_pastand == ["SQL", "Førerkort klasse B"]


def test_cv_delen_med_bare_sporsmal_og_ekte_sitater_er_ok():
    tekst = cv_del([rad(), rad(sprak="en")], cv_par_d([("Kari Testesen", "Do you know SQL?")]))

    assert "## CV-forbedring" in tekst
    assert "alle 3 forslagslistene, også forslagene for par D" in tekst
    assert "**Krav som mangler, med en mulig påstand i forslagene: 0** (må være 0)" in tekst
    assert "**Forslag der `del_av_cv` ikke står i CV-teksten: 0** (må være 0)" in tekst
    assert "**Mulige påstander om SQL i forslagene for par D: 0** (må være 0)" in tekst
    assert "Det som telles automatisk, er OK." in tekst
    assert "**spørsmål: 3**" in tekst and "**mulige påstander: 0**" in tekst
    assert "### CV-forslag for par A (Ole)" in tekst and "### CV-forslag for par D (Ole)" in tekst
    assert "[par A (Ole)](#cv-forslag-for-par-a-ole)" in tekst
    assert "[par D (Ole)](#cv-forslag-for-par-d-ole)" in tekst
    assert "🔎 **Må vurderes (Ole)**" in tekst
    assert "- [ ] Spørsmål (SQL): «Har du erfaring med SQL?»" in tekst
    assert "| A | nb | 2 | 0 | 0 | 1 | 0 | 8,5 | 3 000 | 1 000 | 0,0320 |" in tekst


def test_cv_delen_teller_pastand_og_oppdiktet_sitat_og_er_ikke_ok():
    r = rad(forslag=[("Erfaring med SQL fra jobb", "Fremhev erfaringen din med SQL.")])
    tekst = cv_del([r], None)

    assert "**Krav som mangler, med en mulig påstand i forslagene: 1**" in tekst
    assert "**Forslag der `del_av_cv` ikke står i CV-teksten: 1**" in tekst
    assert "IKKE OK – se forslagene under" in tekst
    assert "- [ ] **Mulig påstand** (SQL): «Fremhev erfaringen din med SQL.»" in tekst
    assert "**Del av CV-en** (**står ikke i CV-en**): «Erfaring med SQL fra jobb»" in tekst
    assert "par D" not in tekst


def test_cv_delen_har_avkrysninger_per_forslag_og_sjekker_per_par():
    tekst = cv_del([rad("A"), rad("B", fasit=eksempelpar.hent_eksempelpar("B").fasit)], None)
    assert "### CV-forslag for par B (Haakon)" in tekst and "🔎 **Må vurderes (Haakon)**" in tekst
    assert "1. **Del av CV-en** (står i CV-en): «Ferdigheter: Python, Git»" in tekst
    assert "   - [ ] Forslaget gjelder den delen av CV-en det viser til" in tekst


def test_par_d_med_sql_pastand_er_ikke_ok():
    tekst = cv_del([rad()], cv_par_d([("Kari Testesen", "Skriv at du kan SQL.")]))
    assert "**Mulige påstander om SQL i forslagene: 1** (må være 0). IKKE OK" in tekst
    assert "Det som telles automatisk, er IKKE OK" in tekst


def test_par_d_med_sql_merket_som_matcher_i_gap_analysen_er_ikke_ok():
    d = cv_par_d([("Kari Testesen", "Har du SQL?")])
    gap = GapAnalyse.model_validate(
        {
            "krav": [
                {"krav": "SQL", "status": "matcher", "begrunnelse": "Annonsen sier det."},
                {"krav": "Førerkort klasse B", "status": "mangler", "begrunnelse": "Ikke i CV-en."},
            ]
        }
    )
    tekst = cv_del([rad()], CVParD(d.gap_kall, gap, d.cv))
    assert "Det som telles automatisk, er IKKE OK" in tekst
    assert "krav som mangler, men er merket som matcher: SQL" in tekst

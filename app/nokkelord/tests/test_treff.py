"""FR-19, FR-20, SM-6: finne nøkkelordene i annonsen og matche dem mot CV-en (AD-7).

Testene bruker ikke databasen og ikke nettverket (AD-17). Testen mot fasiten for
eksempelpar A, B og C kommer når `hent_eksempelpar` finnes (story 4.5, issue #98).
"""

import unicodedata

import pytest

import nokkelord
from nokkelord.modeller import Nokkelord, Nokkelordresultat
from nokkelord.treff import _nokkel, ordliste


def grunnformer(annonse: str, onskede: list[str] | None = None) -> list[str]:
    return [ord.grunnform for ord in nokkelord.finn_nokkelord(annonse, onskede or [])]


def ord_fra_listen(grunnform: str) -> Nokkelord:
    return next(ord for ord in ordliste() if ord.grunnform == grunnform)


# Hele ord (AD-7)


def test_tegn_i_ordet_gir_treff():
    assert grunnformer("Du kan C#, C++ og .NET.") == [".NET", "C#", "C++"]


def test_del_av_et_lengre_ord_gir_ikke_treff():
    assert grunnformer("Erfaring med Javascript-rammeverk og pythonic kode.") == ["JavaScript"]


def test_synonym_inni_et_lengre_ord_gir_ikke_treff():
    assert grunnformer("Vi bruker Visma eAccounting.") == ["Visma"]


def test_bachelor_med_apostrof():
    assert grunnformer("Bachelor's degree in economics.") == ["bachelor"]


# Mellomrom og linjeskift


def test_mellomrom_i_skrivematen_matcher_linjeskift():
    assert grunnformer("Krav: førerkort\nklasse B.") == ["førerkort klasse B"]


def test_mellomrom_i_skrivematen_matcher_flere_mellomrom():
    assert grunnformer("Power  BI og Google\t\tAnalytics") == ["Google Analytics", "Power BI"]


# Lengste treff vinner i annonsen


def test_lengste_treff_vinner_i_annonsen():
    assert grunnformer("Krav: førerkort klasse B.") == ["førerkort klasse B"]


def test_generelt_forerkort_uten_klasse():
    assert grunnformer("Vi krever førerkort.") == ["førerkort"]


def test_begge_nar_de_star_hver_for_seg():
    annonse = "Du har førerkort. Klasse er ikke viktig, men førerkort klasse BE er en fordel."
    assert grunnformer(annonse) == ["førerkort", "førerkort klasse BE"]


def test_synonym_av_samme_nokkelord_fjerner_ikke_seg_selv():
    assert grunnformer("Vi bruker ASP.NET.") == [".NET"]


# Store og små bokstaver (FR-20)


@pytest.mark.parametrize(
    "annonse",
    [
        "You must react quickly.",
        "You will excel at teamwork.",
        "A word of advice.",
    ],
)
def test_skiller_store_og_sma_gir_ikke_treff_pa_vanlige_ord(annonse):
    assert grunnformer(annonse) == []


def test_skiller_store_og_sma_gir_treff_pa_grunnformen():
    assert grunnformer("Vi bruker React, Excel og Word.") == ["Excel", "React", "Word"]


def test_synonymer_matches_uten_hensyn_til_store_og_sma():
    assert grunnformer("Du kan regneark og microsoft word.") == ["Excel", "Word"]


def test_vanlige_nokkelord_ignorerer_store_og_sma_i_annonsen():
    assert grunnformer("python, GIT og sql") == ["Git", "Python", "SQL"]


def test_match_ignorerer_store_og_sma_ogsa_med_flagget():
    resultat = nokkelord.match("Jeg kan excel og react.", [ord_fra_listen("Excel"), ord_fra_listen("React")])
    assert resultat.funnet == ["Excel", "React"]
    assert resultat.mangler == []


# Ønskede nøkkelord


def test_onsket_nokkelord_utenfor_ordlisten_er_med():
    funnet = nokkelord.finn_nokkelord("Vi bruker Python.", ["Jira"])
    assert funnet == [Nokkelord(grunnform="Jira"), ord_fra_listen("Python")]


def test_onsket_nokkelord_i_ordlisten_blir_nokkelordet_fra_listen_en_gang():
    funnet = nokkelord.finn_nokkelord("Vi bruker Python.", ["python", "Regneark", "  PYTHON  "])
    assert funnet == [ord_fra_listen("Excel"), ord_fra_listen("Python")]


def test_tomme_og_like_onskede_nokkelord_fjernes():
    assert grunnformer("", ["", "   ", "Jira", "jira"]) == ["Jira"]


def test_to_synonymer_for_samme_nokkelord_gir_det_en_gang():
    assert grunnformer("", ["Microsoft Excel", "regneark"]) == ["Excel"]


def test_onsket_nokkelord_far_ett_mellomrom_mellom_ordene():
    assert grunnformer("", ["  Machine \t  learning\n"]) == ["Machine learning"]
    assert grunnformer("", ["Machine learning", "machine   LEARNING"]) == ["Machine learning"]


def test_onsket_nokkelord_fjerner_ikke_nokkelord_fra_listen():
    assert grunnformer("Erfaring med SQL Server.", ["SQL Server"]) == ["SQL", "SQL Server"]


def test_onsket_nokkelord_matches_som_hele_ord_i_cv_en():
    funnet = nokkelord.finn_nokkelord("", ["Jira", "C#"])
    resultat = nokkelord.match("Brukte jira daglig. Kan C#.", funnet)
    assert resultat.funnet == ["C#", "Jira"]
    assert nokkelord.match("Jiraffe", [Nokkelord(grunnform="Jira")]).mangler == ["Jira"]


# match mot CV-en


def test_forerkort_i_annonsen_er_funnet_med_klasse_i_cv_en():
    resultat = nokkelord.match("Førerkort klasse B", [ord_fra_listen("førerkort")])
    assert resultat.funnet == ["førerkort"]


def test_ett_synonym_i_cv_en_holder():
    resultat = nokkelord.match("Har brukt PostgreSQL i fem år.", [ord_fra_listen("SQL")])
    assert resultat == Nokkelordresultat(funnet=["SQL"], mangler=[], andel=1.0)


def test_andel_og_sortering():
    navn = ["SQL", "Python", "førerkort klasse B", "Git", "engelsk", "Tripletex"]
    resultat = nokkelord.match("Python, Git og engelsk", [ord_fra_listen(n) for n in navn])
    assert resultat.funnet == ["engelsk", "Git", "Python"]
    assert resultat.mangler == ["førerkort klasse B", "SQL", "Tripletex"]
    assert resultat.andel == pytest.approx(0.5, abs=0.001)


def test_ingen_nokkelord_gir_andel_null_og_tomme_lister():
    assert nokkelord.match("Hva som helst", []) == Nokkelordresultat(funnet=[], mangler=[], andel=0.0)


def test_annonse_uten_nokkelord_gir_tom_liste():
    assert nokkelord.finn_nokkelord("Vi søker en blid og positiv medarbeider.", []) == []


def test_match_hopper_over_tom_grunnform_og_tomme_synonymer():
    tom = Nokkelord(grunnform="  ")
    assert nokkelord.match(", x", [tom]) == Nokkelordresultat(funnet=[], mangler=[], andel=0.0)
    med_tomt_synonym = Nokkelord(grunnform="Jira", synonymer=["", " "])
    assert nokkelord.match(", x.", [med_tomt_synonym]).mangler == ["Jira"]


def test_samme_grunnform_telles_en_gang_i_match():
    python = ord_fra_listen("Python")
    resultat = nokkelord.match("Python", [python, python, Nokkelord(grunnform="SQL")])
    assert resultat.funnet == ["Python"]
    assert resultat.mangler == ["SQL"]
    assert resultat.andel == pytest.approx(0.5)


# Unicode og apostrofer


def test_dekomponert_og_sammensatt_a_er_likt():
    dekomponert = unicodedata.normalize("NFD", "Krav: legemiddelhåndtering")
    assert dekomponert != unicodedata.normalize("NFC", dekomponert)
    assert grunnformer(dekomponert) == ["legemiddelhåndtering"]
    resultat = nokkelord.match(dekomponert, [ord_fra_listen("legemiddelhåndtering")])
    assert resultat.funnet == ["legemiddelhåndtering"]


def test_dekomponert_onsket_nokkelord_far_sammensatt_grunnform():
    dekomponert = unicodedata.normalize("NFD", "Sjåfør")
    assert dekomponert != "Sjåfør"
    assert grunnformer("", [dekomponert]) == ["Sjåfør"]


def test_ligaturer_fra_pdf_gir_treff():
    resultat = nokkelord.match("Kurs i ﬁrst aid. Brukte ﬁken.", [ord_fra_listen("førstehjelp"), ord_fra_listen("Fiken")])
    assert resultat.funnet == ["Fiken", "førstehjelp"]


@pytest.mark.parametrize("apostrof", ["’", "‘", "ʼ", "´", "`"])
def test_andre_apostrofer_gir_treff(apostrof):
    assert grunnformer(f"A driver{apostrof}s licence is required.") == ["førerkort"]
    cv = f"Bachelor{apostrof}s degree"
    assert nokkelord.match(cv, [ord_fra_listen("bachelor")]).funnet == ["bachelor"]


# Samme inndata gir samme utdata


def test_samme_inndata_gir_samme_utdata():
    annonse = "Vi søker deg med Python, SQL, Git, React og førerkort klasse B. Engelsk er et krav."
    onskede = ["Jira", "regneark"]
    forste = nokkelord.finn_nokkelord(annonse, onskede)
    andre = nokkelord.finn_nokkelord(annonse, onskede)
    assert forste == andre
    assert [ord.grunnform for ord in forste] == sorted((ord.grunnform for ord in forste), key=str.casefold)
    cv = "Python, git og engelsk"
    assert nokkelord.match(cv, forste) == nokkelord.match(cv, andre)


def test_resultatet_kan_endres_uten_a_endre_ordlisten():
    funnet = nokkelord.finn_nokkelord("Python", [])
    funnet[0].synonymer.append("Slange")
    assert "Slange" not in ord_fra_listen("Python").synonymer


# Ordlisten


def test_ingen_skrivemate_star_under_to_nokkelord():
    sett: dict[str, str] = {}
    for ord in ordliste():
        for skrivemate in [ord.grunnform, *ord.synonymer]:
            nokkel = _nokkel(skrivemate)
            assert nokkel not in sett, f"«{skrivemate}» står under både {sett[nokkel]} og {ord.grunnform}"
            sett[nokkel] = ord.grunnform

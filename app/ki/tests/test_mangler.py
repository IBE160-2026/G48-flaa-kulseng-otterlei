"""FR-8: samle_mangler() i ki/mangler.py samler kravene og nøkkelordene som mangler."""

from ki.mangler import samle_mangler
from ki.modeller import GapAnalyse
from nokkelord.modeller import Nokkelordresultat


def gap(**status: str) -> GapAnalyse:
    return GapAnalyse.model_validate(
        {"krav": [{"krav": krav, "status": s, "begrunnelse": "."} for krav, s in status.items()]}
    )


def nokkelord(*mangler: str) -> Nokkelordresultat:
    return Nokkelordresultat(funnet=[], mangler=list(mangler), andel=0.0)


def test_bare_krav_med_status_mangler_tas_med():
    assert samle_mangler(gap(Python="matcher", SQL="mangler"), nokkelord()) == ["SQL"]


def test_duplikat_uansett_store_og_sma_bokstaver_gir_ett_element():
    assert samle_mangler(gap(SQL="mangler"), nokkelord("sql")) == ["SQL"]


def test_forste_skrivemate_beholdes_og_gap_analysen_kommer_forst():
    assert samle_mangler(gap(docker="mangler"), nokkelord("Docker", "DOCKER")) == ["docker"]
    assert samle_mangler(gap(), nokkelord("Docker", "docker")) == ["Docker"]


def test_bare_nokkelord_nar_gap_analysen_ikke_har_mangler():
    assert samle_mangler(gap(Python="matcher"), nokkelord("Docker")) == ["Docker"]


def test_listen_sorteres_uten_hensyn_til_store_og_sma_bokstaver():
    resultat = samle_mangler(
        gap(SQL="mangler", **{"Førerkort klasse B": "mangler"}), nokkelord("azure", "Docker")
    )
    assert resultat == ["azure", "Docker", "Førerkort klasse B", "SQL"]


def test_ingenting_mangler_gir_tom_liste():
    assert samle_mangler(gap(Python="matcher"), nokkelord()) == []


def test_mellomrom_for_og_etter_gir_ikke_duplikater():
    assert samle_mangler(gap(**{"SQL ": "mangler"}), nokkelord(" sql", "SQL")) == ["SQL"]


def test_tomme_elementer_hoppes_over():
    assert samle_mangler(gap(**{" ": "mangler"}), nokkelord("", "Docker", "\t")) == ["Docker"]

"""FR-10, FR-11, AD-6: eksempel_hash, svarfil, finn_par og finn_eksempelpar i ki/eksempelpar.py.

De fleste testene bruker egne eksempelpar (`eksempler` i conftest.py). Testene
nederst bruker de ekte filene i `testdata/eksempler/` og den ekte `les_cv`
(story 2.1, issue #75).
"""

import hashlib
from pathlib import Path

import pydantic
import pytest
from django.conf import settings as django_settings

from dokumenter.pdf_innlesing import les_cv
from ki import eksempelpar
from ki.tests.conftest import ANNONSE, CV


def med_crlf(tekst: str) -> str:
    return tekst.replace("\n", "\r\n")


def test_eksempel_hash_er_sha256_av_de_normaliserte_tekstene():
    forventet = hashlib.sha256("CV\n\x1e\nAnnonse".encode("utf-8")).hexdigest()
    assert eksempelpar.eksempel_hash("  CV \r\n", "Annonse\n\n\n") == forventet


def test_eksempel_hash_er_lik_med_crlf_og_ulik_med_endret_tekst():
    hash_a = eksempelpar.eksempel_hash(CV["A"], ANNONSE["A"])
    assert eksempelpar.eksempel_hash(med_crlf(CV["A"]), med_crlf(ANNONSE["A"])) == hash_a
    assert eksempelpar.eksempel_hash(CV["A"] + "\nSertifikat klasse B", ANNONSE["A"]) != hash_a


def test_cv_og_annonse_kan_ikke_flyte_over_i_hverandre():
    assert eksempelpar.eksempel_hash("a\nb", "c") != eksempelpar.eksempel_hash("a", "b\nc")


def test_eksemplene_ligger_i_testdata_eksempler_som_standard():
    assert Path(django_settings.EKSEMPLER_DIR) == Path(django_settings.BASE_DIR) / "testdata" / "eksempler"


@pytest.mark.parametrize(
    ("operasjon", "innstillinger", "filnavn"),
    [
        ("gap_analyse", {"sprak": "en"}, "gap_analyse__en.json"),
        ("cv_forbedring", {"sprak": "nb"}, "cv_forbedring__nb.json"),
        ("nokkelord_forklaring", {"sprak": "nb"}, "nokkelord_forklaring__nb.json"),
        (
            "brev",
            {"sprak": "nb", "tone": "formell", "svarform": "fullt_utkast"},
            "brev__nb__formell__fullt_utkast.json",
        ),
        (
            "brev",
            {"svarform": "kun_forslag", "tone": "uformell", "sprak": "en"},
            "brev__en__uformell__kun_forslag.json",
        ),
    ],
)
def test_svarfil_gir_filnavnet_i_svar_mappen_til_paret(settings, tmp_path, operasjon, innstillinger, filnavn):
    settings.EKSEMPLER_DIR = tmp_path
    assert eksempelpar.svarfil("A", operasjon, **innstillinger) == tmp_path / "A" / "svar" / filnavn


@pytest.mark.parametrize(
    ("operasjon", "innstillinger"),
    [
        ("ukjent", {"sprak": "nb"}),
        ("gap_analyse", {}),
        ("gap_analyse", {"sprak": "de"}),
        ("gap_analyse", {"sprak": "nb", "tone": "formell"}),
        ("brev", {"sprak": "nb"}),
        ("brev", {"sprak": "nb", "tone": "sint", "svarform": "fullt_utkast"}),
    ],
)
def test_svarfil_avviser_ukjente_operasjoner_og_innstillinger(operasjon, innstillinger):
    with pytest.raises(ValueError):
        eksempelpar.svarfil("A", operasjon, **innstillinger)


@pytest.mark.parametrize("par", ["A", "B", "C"])
def test_finn_par_gir_treff_for_a_b_og_c(eksempler, par):
    assert eksempelpar.finn_par(CV[par], ANNONSE[par]) == par


@pytest.mark.parametrize("par", ["A", "B", "C"])
def test_finn_par_gir_treff_ogsa_med_crlf(eksempler, par):
    assert eksempelpar.finn_par(med_crlf(CV[par]), med_crlf(ANNONSE[par])) == par


def test_finn_par_gir_ingen_treff_for_endret_cv(eksempler):
    assert eksempelpar.finn_par(CV["A"] + "\nSertifikat klasse B", ANNONSE["A"]) is None


def test_par_d_er_ikke_med_i_testmodus(eksempler):
    assert eksempelpar.finn_par(CV["D"], ANNONSE["D"]) is None


def test_finn_par_leser_cv_fila_til_paret(eksempler):
    eksempelpar.finn_par(CV["A"], ANNONSE["A"])
    assert sorted(eksempler.les_cv_kall) == ["cv.pdf", "cv.pdf", "cv.txt"]


def test_hashene_regnes_ut_forste_gang_og_huskes(eksempler):
    assert eksempler.les_cv_kall == []

    for par in ["A", "B", "C", "A"]:
        eksempelpar.finn_par(CV[par], ANNONSE[par])

    assert len(eksempler.les_cv_kall) == 3


def test_hashene_lagres_ikke_pa_disk(eksempler):
    for_ = sorted(eksempler.mappe.rglob("*"))
    eksempelpar.finn_par(CV["A"], ANNONSE["A"])
    assert sorted(eksempler.mappe.rglob("*")) == for_


# De ekte eksempelfilene og den ekte les_cv (story 2.1, issue #75)

EKTE = Path(django_settings.EKSEMPLER_DIR)


def ekte_tekster(par: str) -> tuple[str, str]:
    cv_fil = eksempelpar._cv_fil(par)
    cv_tekst = les_cv(cv_fil.name, cv_fil.read_bytes())
    return cv_tekst, (EKTE / par / "annonse.txt").read_text(encoding="utf-8")


@pytest.mark.parametrize("par", ["A", "B", "C"])
def test_finn_par_gir_paret_for_de_ekte_filene(par):
    assert eksempelpar._cv_fil(par).parent == EKTE / par
    assert eksempelpar.finn_par(*ekte_tekster(par)) == par


def test_finn_par_gir_ingen_treff_for_det_ekte_paret_d():
    assert eksempelpar.finn_par(*ekte_tekster("D")) is None


# finn_eksempelpar (story 3.2, AD-6): annonsen i steg 2 fylles inn fra paret


@pytest.mark.parametrize("par", ["A", "B", "C"])
def test_finn_eksempelpar_gir_paret_til_cv_teksten(eksempler, par):
    assert eksempelpar.finn_eksempelpar(CV[par]) == par
    assert eksempelpar.finn_eksempelpar(med_crlf(CV[par]) + "  \n\n\n") == par


def test_finn_eksempelpar_gir_aldri_d(eksempler):
    # D har samme CV som A, så CV-en til D gir A, aldri D (AD-6).
    assert eksempelpar.finn_eksempelpar(CV["D"]) == "A"


def test_finn_eksempelpar_gir_none_for_endret_eller_annen_tekst(eksempler):
    assert eksempelpar.finn_eksempelpar(CV["A"] + "\nSertifikat klasse B") is None
    assert eksempelpar.finn_eksempelpar("Helt annen CV") is None
    assert eksempelpar.finn_eksempelpar("") is None


def test_finn_eksempelpar_leser_cv_filene_bare_en_gang(eksempler):
    eksempelpar.finn_eksempelpar(CV["A"])
    eksempelpar.finn_eksempelpar(CV["B"])
    assert sorted(eksempler.les_cv_kall) == ["cv.pdf", "cv.pdf", "cv.txt"]


@pytest.mark.parametrize("par", ["A", "B", "C"])
def test_finn_eksempelpar_gir_paret_for_de_ekte_filene(par):
    assert eksempelpar.finn_eksempelpar(ekte_tekster(par)[0]) == par


def test_finn_eksempelpar_gir_aldri_d_for_de_ekte_filene():
    assert eksempelpar.finn_eksempelpar(ekte_tekster("D")[0]) == "A"


def test_cv_kilden_til_d_er_lik_den_til_a():
    """D har samme CV som A og brukes bare i evalueringen (AD-6)."""
    a = (EKTE / "A" / "cv_kilde.txt").read_text(encoding="utf-8")
    assert (EKTE / "D" / "cv_kilde.txt").read_text(encoding="utf-8") == a


# hent_eksempelpar, Fasit og kildetekst (story 4.5, AD-6, AD-17)


@pytest.mark.parametrize("par", eksempelpar.ALLE_PAR)
def test_fasiten_for_de_ekte_parene_kan_leses(par):
    eksempel = eksempelpar.hent_eksempelpar(par)
    assert eksempel.fasit.par == par
    assert eksempel.fasit.krav_mangler
    assert eksempel.annonse.strip()
    assert eksempel.cv_fil.exists()


def test_ukjent_par_gir_feil():
    with pytest.raises(ValueError):
        eksempelpar.hent_eksempelpar("E")


def test_fasit_med_ukjent_felt_avvises():
    with pytest.raises(pydantic.ValidationError):
        eksempelpar.FasitKrav.model_validate({"krav": "SQL", "alias": [], "ukjent": 1})


def test_kildeteksten_til_c_har_ikke_kolonnemerker_men_begge_kolonnene():
    tekst, fil = eksempelpar.kildetekst("C")
    assert fil == "cv_kilde.txt"
    assert "[VENSTRE]" not in tekst and "[HØYRE]" not in tekst
    assert tekst.index("FERDIGHETER") < tekst.index("PROFIL")


def test_kildeteksten_til_b_er_cv_txt():
    tekst, fil = eksempelpar.kildetekst("B")
    assert fil == "cv.txt"
    assert tekst == (Path(django_settings.EKSEMPLER_DIR) / "B" / "cv.txt").read_text(encoding="utf-8")

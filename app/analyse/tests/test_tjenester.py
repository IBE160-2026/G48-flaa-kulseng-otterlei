"""FR-1, FR-2, AD-2, AD-8, AD-9, AD-10, AD-22: tjenestene i analyse (story 5.3).

- `siste_steg` gir 1 uten CV, 2 med CV, 3 med `Analyse` og 4 med `Brev`, og
  `sti_til_siste_steg` gir stien fra `kjerne.fremdrift.STEG`.
- `hent_brev` gir bare brevet til brukeren selv, eller `None`, og hopper over
  avsnitt og punkter som er tomme etter `strip()` (beslutning 3A, issue #108),
  uten å endre det som er lagret.
- `avsnitt` og `punkter` ligger kryptert i databasen (AD-9).
- Story 2.2: `siste_steg` leser ikke de krypterte feltene, og `CVForbedring`
  alene gir ikke steg 4. En ny opplasting med `dokumenter.tjenester.lagre_cv`
  sletter `Analyse`, `Brev` og `CVForbedring` (AD-8).
- Story 2.3: `lagre_cv_tekst` sletter kjeden når teksten er endret etter
  `normaliser()`, og beholder den når teksten er uendret eller ikke kan
  lagres. `har_analyse` ser analysen gjennom `cv.analyse`.

Testene for 2.2 og 2.3 står her, fordi `dokumenter` ikke importerer
`analyse` (AD-2).
"""

from pathlib import Path

import pytest
from django.conf import settings
from django.db import connection

from analyse import tjenester
from analyse.models import Analyse, Brev, CVForbedring
from dokumenter.models import CV
from dokumenter.tjenester import har_analyse, lagre_cv, lagre_cv_tekst
from kjerne.feil import BrukerFeil
from kjerne.grenser import CV_TEKST_MAKS
from kjerne.kryptering import dekrypter
from kjerne.valg import Sprak, Svarform, Tone
from kontoer.models import Bruker

pytestmark = pytest.mark.django_db


def lag_bruker(epost: str = "emma@eksempel.no") -> Bruker:
    return Bruker.objects.create_user(epost, password="hemmelig1")


def lag_cv(bruker: Bruker) -> CV:
    return CV.objects.create(bruker=bruker, filnavn="cv.txt", fil=b"CV", tekst="CV")


def lag_analyse(bruker: Bruker) -> Analyse:
    return Analyse.objects.create(cv=lag_cv(bruker))


def lag_brev(bruker: Bruker, **felt) -> Brev:
    return Brev.objects.create(analyse=lag_analyse(bruker), **felt)


@pytest.mark.parametrize(
    ("lag", "steg", "sti"),
    [
        (lambda bruker: None, 1, "/cv/"),
        (lag_cv, 2, "/analyse/"),
        (lag_analyse, 3, "/resultat/"),
        (lag_brev, 4, "/resultat/brev/"),
    ],
)
def test_siste_steg_leses_av_radene(lag, steg, sti):
    bruker = lag_bruker()
    lag(bruker)
    assert tjenester.siste_steg(bruker) == steg
    assert tjenester.sti_til_siste_steg(bruker) == sti


def test_siste_steg_ser_bare_pa_brukerens_egne_rader():
    lag_brev(lag_bruker("jonas@eksempel.no"))
    assert tjenester.siste_steg(lag_bruker()) == 1


def test_hent_brev_uten_brev_gir_none():
    bruker = lag_bruker()
    assert tjenester.hent_brev(bruker) is None
    lag_analyse(bruker)
    assert tjenester.hent_brev(bruker) is None


def test_hent_brev_gir_bare_brukerens_eget_brev():
    emma = lag_bruker()
    jonas = lag_bruker("jonas@eksempel.no")
    lag_brev(emma, avsnitt=["Emmas brev."])
    lag_brev(jonas, avsnitt=["Jonas sitt brev."])
    assert tjenester.hent_brev(emma).avsnitt == ["Emmas brev."]
    assert tjenester.hent_brev(jonas).avsnitt == ["Jonas sitt brev."]


def test_hent_brev_gir_feltene_og_spraket():
    bruker = lag_bruker()
    brev = Brev.objects.create(
        analyse=Analyse.objects.create(cv=lag_cv(bruker), sprak=Sprak.ENGELSK),
        svarform=Svarform.KUN_FORSLAG,
        tone=Tone.UFORMELL,
        punkter=["Nevn Python.", "Nevn Git."],
    )
    hentet = tjenester.hent_brev(bruker)
    assert hentet.pk == brev.pk
    assert hentet.svarform == Svarform.KUN_FORSLAG
    assert hentet.tone == Tone.UFORMELL
    assert hentet.punkter == ["Nevn Python.", "Nevn Git."]
    assert hentet.avsnitt == []
    assert hentet.analyse.sprak == Sprak.ENGELSK


def test_hent_brev_hopper_over_tomme_avsnitt_og_punkter_uten_a_lagre():
    bruker = lag_bruker()
    brev = lag_brev(bruker, avsnitt=["Første.", "", "  \n ", "Andre."], punkter=["", " "])
    hentet = tjenester.hent_brev(bruker)
    assert hentet.avsnitt == ["Første.", "Andre."]
    assert hentet.punkter == []
    # Det som er lagret, er ikke endret.
    brev.refresh_from_db()
    assert brev.avsnitt == ["Første.", "", "  \n ", "Andre."]


def test_standardverdiene():
    bruker = lag_bruker()
    brev = lag_brev(bruker)
    brev.refresh_from_db()
    assert brev.svarform == Svarform.FULLT_UTKAST
    assert brev.tone == Tone.FORMELL
    assert brev.avsnitt == []
    assert brev.punkter == []
    assert brev.analyse.sprak == Sprak.NORSK


def test_avsnitt_og_punkter_er_kryptert_i_databasen():
    lag_brev(lag_bruker(), avsnitt=["Hemmelig avsnitt."], punkter=["Hemmelig punkt."])
    with connection.cursor() as cursor:
        cursor.execute("SELECT avsnitt, punkter FROM analyse_brev")
        avsnitt, punkter = cursor.fetchone()
    assert avsnitt.startswith("gAAAAA")
    assert punkter.startswith("gAAAAA")
    assert "Hemmelig" not in avsnitt + punkter
    assert dekrypter(avsnitt).decode("utf-8") == '["Hemmelig avsnitt."]'
    assert dekrypter(punkter).decode("utf-8") == '["Hemmelig punkt."]'


def test_brevtekst_fullt_utkast_har_tom_linje_mellom_avsnittene():
    brev = Brev(svarform=Svarform.FULLT_UTKAST, avsnitt=["Første.", "Andre."])
    assert tjenester.brevtekst(brev) == "Første.\n\nAndre."


def test_brevtekst_kun_forslag_har_tankestrek_foran_hvert_punkt():
    brev = Brev(svarform=Svarform.KUN_FORSLAG, punkter=["Nevn Python.", "Nevn Git."])
    assert tjenester.brevtekst(brev) == "– Nevn Python.\n– Nevn Git."


def test_brevtekst_folger_svarform_og_ikke_feltet_med_innhold():
    brev = Brev(svarform=Svarform.KUN_FORSLAG, avsnitt=["Avsnitt."], punkter=["Punkt."])
    assert tjenester.brevtekst(brev) == "– Punkt."


def test_brevtekst_tomme_linjer_inne_i_et_avsnitt_blir_ett_linjeskift():
    # Eksporten i Epic 7 deler fullt utkast på tomme linjer, så et avsnitt må ikke ha dem.
    brev = Brev(svarform=Svarform.FULLT_UTKAST, avsnitt=["Hei,\n\n  \nSlik.", "Hilsen\nEmma"])
    assert tjenester.brevtekst(brev) == "Hei,\nSlik.\n\nHilsen\nEmma"


def test_brevtekst_linjeskift_inne_i_et_punkt_blir_mellomrom():
    # Eksporten i Epic 7 deler kun forslag på linjeskift, så et punkt må stå på én linje.
    brev = Brev(svarform=Svarform.KUN_FORSLAG, punkter=["  Nevn\n  Python. ", "Git"])
    assert tjenester.brevtekst(brev) == "– Nevn Python.\n– Git"


def test_brevtekst_uten_innhold_gir_tom_tekst():
    assert tjenester.brevtekst(Brev(svarform=Svarform.FULLT_UTKAST)) == ""
    assert tjenester.brevtekst(Brev(svarform=Svarform.KUN_FORSLAG)) == ""


# Story 2.2: siste_steg og en ny CV.

B_TXT = (Path(settings.EKSEMPLER_DIR) / "B" / "cv.txt").read_bytes()


def test_cv_forbedring_alene_gir_ikke_steg_4():
    bruker = lag_bruker()
    CVForbedring.objects.create(analyse=lag_analyse(bruker))
    assert tjenester.siste_steg(bruker) == 3


def test_siste_steg_leser_ikke_de_krypterte_feltene(django_assert_max_num_queries):
    # Uleselige verdier ville gitt Dekrypteringsfeil om feltene ble lest.
    bruker = lag_bruker()
    lag_brev(bruker)
    with connection.cursor() as cursor:
        cursor.execute("UPDATE dokumenter_cv SET filnavn = 'x', fil = 'x', tekst = 'x'")
    with django_assert_max_num_queries(3):
        assert tjenester.siste_steg(bruker) == 4


def test_ny_opplasting_sletter_analysen_og_resten():
    bruker = lag_bruker()
    brev = lag_brev(bruker)
    CVForbedring.objects.create(analyse=brev.analyse)
    lagre_cv(bruker, "cv.txt", B_TXT)
    assert CV.objects.count() == 1
    assert not Analyse.objects.exists()
    assert not Brev.objects.exists()
    assert not CVForbedring.objects.exists()
    assert tjenester.siste_steg(bruker) == 2


def test_mislykket_opplasting_beholder_analysen():
    bruker = lag_bruker()
    lag_analyse(bruker)
    with pytest.raises(BrukerFeil):
        lagre_cv(bruker, "cv.docx", b"PK\x03\x04")
    assert Analyse.objects.exists()
    assert tjenester.siste_steg(bruker) == 3


# Story 2.3: rettet CV-tekst og analysen (FR-2, AD-8)


def test_endret_tekst_sletter_analysen_og_resten():
    bruker = lag_bruker()
    brev = lag_brev(bruker)
    CVForbedring.objects.create(analyse=brev.analyse)
    lagre_cv_tekst(bruker, "CV med rettet tekst")
    assert CV.objects.get(bruker=bruker).tekst == "CV med rettet tekst"
    assert not Analyse.objects.exists()
    assert not Brev.objects.exists()
    assert not CVForbedring.objects.exists()
    assert tjenester.siste_steg(bruker) == 2


def test_uendret_tekst_etter_normaliser_beholder_analysen():
    bruker = lag_bruker()
    lag_brev(bruker)  # tekst="CV"
    lagre_cv_tekst(bruker, "  CV \r\n")
    assert Analyse.objects.exists()
    assert Brev.objects.exists()
    assert tjenester.siste_steg(bruker) == 4


@pytest.mark.parametrize(
    "tekst", ["", "   ", "a" * (CV_TEKST_MAKS + 1)], ids=["tom", "mellomrom", "for lang"]
)
def test_mislykket_retting_beholder_analysen(tekst):
    bruker = lag_bruker()
    lag_analyse(bruker)
    with pytest.raises(BrukerFeil):
        lagre_cv_tekst(bruker, tekst)
    assert CV.objects.get().tekst == "CV"
    assert Analyse.objects.exists()


def test_endret_tekst_sletter_ikke_analysen_til_en_annen_bruker():
    emma = lag_bruker()
    jonas = lag_bruker("jonas@eksempel.no")
    lag_analyse(emma)
    lag_brev(jonas)
    lagre_cv_tekst(emma, "Emma rettet")
    assert not Analyse.objects.filter(cv__bruker=emma).exists()
    assert Analyse.objects.filter(cv__bruker=jonas).exists()
    assert tjenester.siste_steg(jonas) == 4


def test_har_analyse():
    emma = lag_bruker()
    jonas = lag_bruker("jonas@eksempel.no")
    lag_analyse(emma)
    lag_cv(jonas)
    assert har_analyse(CV.objects.get(bruker=emma)) is True
    assert har_analyse(CV.objects.get(bruker=jonas)) is False


def test_har_analyse_leser_ikke_de_krypterte_feltene(django_assert_num_queries):
    bruker = lag_bruker()
    lag_brev(bruker)
    cv = CV.objects.only("pk").get(bruker=bruker)
    with connection.cursor() as cursor:
        cursor.execute("UPDATE dokumenter_cv SET filnavn = 'x', fil = 'x', tekst = 'x'")
    with django_assert_num_queries(1):
        assert har_analyse(cv) is True

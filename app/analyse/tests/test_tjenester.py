"""AD-2, AD-8, AD-9, AD-10, AD-22: tjenestene i analyse (story 5.3).

- `siste_steg` gir 1 uten CV, 2 med CV, 3 med `Analyse` og 4 med `Brev`, og
  `sti_til_siste_steg` gir stien fra `kjerne.fremdrift.STEG`.
- `hent_brev` gir bare brevet til brukeren selv, eller `None`, og hopper over
  avsnitt og punkter som er tomme etter `strip()` (beslutning 3A, issue #108),
  uten å endre det som er lagret.
- `avsnitt` og `punkter` ligger kryptert i databasen (AD-9).
"""

import pytest
from django.db import connection

from analyse import tjenester
from analyse.models import Analyse, Brev
from dokumenter.models import CV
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

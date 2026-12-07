"""AD-8, AD-21: kjeden CV → Analyse → Brev og CVForbedring, hvert ledd OneToOne med CASCADE."""

import pytest

from analyse.models import Analyse, Brev, CVForbedring
from dokumenter.models import CV
from kontoer.models import Bruker


@pytest.fixture
def kjede(db):
    bruker = Bruker.objects.create_user("ola@eksempel.no", "passord123")
    cv = CV.objects.create(bruker=bruker, filnavn="cv.txt", fil=b"CV", tekst="CV")
    analyse = Analyse.objects.create(cv=cv)
    Brev.objects.create(analyse=analyse)
    CVForbedring.objects.create(analyse=analyse)
    return bruker, cv, analyse


def test_leddene_er_koblet_en_til_en(kjede):
    bruker, cv, analyse = kjede
    assert bruker.cv.analyse == analyse
    assert analyse.brev.analyse == analyse
    assert analyse.cv_forbedring.analyse == analyse


def test_slettet_cv_sletter_analyse_brev_og_cv_forbedring(kjede):
    _, cv, _ = kjede
    cv.delete()
    assert not Analyse.objects.exists()
    assert not Brev.objects.exists()
    assert not CVForbedring.objects.exists()


def test_slettet_analyse_sletter_brev_og_cv_forbedring(kjede):
    _, cv, analyse = kjede
    analyse.delete()
    assert CV.objects.filter(pk=cv.pk).exists()
    assert not Brev.objects.exists()
    assert not CVForbedring.objects.exists()


def test_slettet_bruker_sletter_hele_kjeden(kjede):
    bruker, _, _ = kjede
    bruker.delete()
    assert not CV.objects.exists()
    assert not Analyse.objects.exists()
    assert not Brev.objects.exists()
    assert not CVForbedring.objects.exists()


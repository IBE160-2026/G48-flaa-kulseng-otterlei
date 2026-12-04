"""AD-8, AD-21: skjelettet av CV, koblet til brukeren med OneToOne og CASCADE."""

import pytest
from django.db import IntegrityError

from dokumenter.models import CV
from kontoer.models import Bruker


@pytest.fixture
def bruker(db):
    return Bruker.objects.create_user("kari@eksempel.no", "passord123")


def test_brukeren_har_hoyst_en_cv(bruker):
    cv = CV.objects.create(bruker=bruker)
    assert bruker.cv == cv
    with pytest.raises(IntegrityError):
        CV.objects.create(bruker=bruker)


def test_slettet_bruker_sletter_cv_en(bruker):
    CV.objects.create(bruker=bruker)
    bruker.delete()
    assert not CV.objects.exists()

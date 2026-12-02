"""FR-12, FR-13, AD-11: brukermodellen med e-post som brukernavn."""

import pytest
from django.contrib.auth import get_user_model, password_validation
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from kontoer.models import Bruker

pytestmark = pytest.mark.django_db


def test_auth_user_model_er_bruker():
    assert get_user_model() is Bruker
    assert Bruker.USERNAME_FIELD == "email"


def test_epost_lagres_med_sma_bokstaver_uten_mellomrom():
    bruker = Bruker.objects.create_user(" Emma@Eksempel.NO ", password="hemmelig123")
    bruker.refresh_from_db()
    assert bruker.email == "emma@eksempel.no"
    assert bruker.is_active is True
    assert bruker.is_staff is False
    assert bruker.date_joined is not None


def test_passordet_hashes():
    bruker = Bruker.objects.create_user("emma@eksempel.no", password="hemmelig123")
    assert bruker.password != "hemmelig123"
    assert bruker.password.startswith("pbkdf2_sha256$")
    assert bruker.check_password("hemmelig123")


def test_epost_er_unik_uansett_store_og_sma_bokstaver():
    Bruker.objects.create_user("emma@eksempel.no", password="hemmelig123")
    with pytest.raises(IntegrityError), transaction.atomic():
        Bruker.objects.create_user(" EMMA@eksempel.no", password="hemmelig123")


def test_objects_create_normaliserer_epost():
    bruker = Bruker.objects.create(email=" Emma@X.no ")
    bruker.refresh_from_db()
    assert bruker.email == "emma@x.no"


def test_objects_create_avviser_duplikat_med_andre_bokstaver():
    Bruker.objects.create(email="emma@x.no")
    with pytest.raises(IntegrityError), transaction.atomic():
        Bruker.objects.create(email="Emma@X.no")


def test_tom_epost_avvises():
    with pytest.raises(ValueError):
        Bruker.objects.create_user("   ", password="hemmelig123")


def test_innlogging_finner_brukeren_med_annen_skrivemate():
    Bruker.objects.create_user("emma@eksempel.no", password="hemmelig123")
    bruker = Bruker.objects.get_by_natural_key("  EMMA@Eksempel.no ")
    assert bruker.email == "emma@eksempel.no"


def test_clean_normaliserer_epost():
    bruker = Bruker(email=" Emma@Eksempel.NO ")
    bruker.clean()
    assert bruker.email == "emma@eksempel.no"


def test_bare_minstelengde_pa_passordet():
    # FR-12: minst 8 tegn og ingen andre regler, så et kort passord avvises,
    # mens et vanlig eller bare numerisk passord på 8 tegn godtas.
    with pytest.raises(ValidationError):
        password_validation.validate_password("1234567")
    password_validation.validate_password("12345678")
    password_validation.validate_password("password")

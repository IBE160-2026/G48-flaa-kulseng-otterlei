"""AD-8, AD-21: migreringene stemmer med modellene."""

import pytest
from django.core.management import call_command


@pytest.mark.django_db
def test_ingen_endringer_mangler_migrering():
    # Samme som `python manage.py makemigrations --check` (AD-21). Kaster
    # SystemExit hvis en modell er endret uten migrering.
    call_command("makemigrations", "--check", "--dry-run", verbosity=0)


@pytest.mark.django_db
def test_tabellene_for_de_fire_modellene_finnes():
    from django.db import connection

    tabeller = set(connection.introspection.table_names())
    assert {"dokumenter_cv", "analyse_analyse", "analyse_brev", "analyse_cvforbedring"} <= tabeller

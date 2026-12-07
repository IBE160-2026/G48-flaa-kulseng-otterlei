"""URL-ene i kontoer (FR-12, FR-13, FR-17, NFR-4, AD-10, AD-21).

Navnerommet er `kontoer`, for eksempel `kontoer:registrer`. Logg inn og
Logg ut kom i story 1.2 (`kontoer:logg_inn`, `kontoer:logg_ut`), og sletting
av konto i story 1.4 (`kontoer:slett_konto`).
"""

from django.urls import path

from kontoer import views

app_name = "kontoer"

urlpatterns = [
    path("registrer/", views.registrer, name="registrer"),
    path("logg-inn/", views.logg_inn, name="logg_inn"),
    path("logg-ut/", views.logg_ut, name="logg_ut"),
    path("personvern/", views.personvern, name="personvern"),
    path("min-konto/", views.min_konto, name="min_konto"),
    path("min-konto/slett-konto/", views.slett_konto, name="slett_konto"),
]

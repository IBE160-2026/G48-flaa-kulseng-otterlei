"""URL-ene i kontoer (FR-12, NFR-4, AD-21).

Navnerommet er `kontoer`, for eksempel `kontoer:registrer`. Logg inn og
Logg ut kommer i story 1.2, og sletting av konto i story 1.4.
"""

from django.urls import path

from kontoer import views

app_name = "kontoer"

urlpatterns = [
    path("registrer/", views.registrer, name="registrer"),
    path("personvern/", views.personvern, name="personvern"),
    path("min-konto/", views.min_konto, name="min_konto"),
]

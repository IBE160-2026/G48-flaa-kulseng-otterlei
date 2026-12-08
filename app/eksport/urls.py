"""URL-ene i eksport (AD-10, AD-21).

Navnerommet er `eksport`. Story 7.2 la til `eksport:brev`, som tar imot
tekstfeltet i steg 4 med `POST`. Adressen har ingen ID (AD-10).
"""

from django.urls import path

from eksport import views

app_name = "eksport"

urlpatterns = [
    path("resultat/brev/eksport/", views.brev, name="brev"),
]

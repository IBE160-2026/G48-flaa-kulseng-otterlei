"""URL-ene i dokumenter (FR-1, AD-10, AD-21, AD-22).

Navnerommet er `dokumenter`. Steg 1 er `/cv/` (`dokumenter:cv`). Ingen
adresse har en ID (AD-10).
"""

from django.urls import path

from dokumenter import views

app_name = "dokumenter"

urlpatterns = [
    path("cv/", views.cv, name="cv"),
]

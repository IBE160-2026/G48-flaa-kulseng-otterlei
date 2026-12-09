"""URL-ene i dokumenter (FR-1, FR-2, FR-16, AD-2, AD-10, AD-21, AD-22).

Navnerommet er `dokumenter`. Steg 1 er `/cv/` (`dokumenter:cv`), og den
rettede CV-teksten sendes til `/cv/tekst/` (`dokumenter:cv_tekst`).
Bekreftelsessiden for å slette dokumentene er `/min-konto/slett-dokumenter/`
(`dokumenter:slett_dokumenter`, story 2.5). Den står under Min konto, men
hører til `dokumenter`, som eier `CV` (AD-2). Ingen adresse har en ID (AD-10).
"""

from django.urls import path

from dokumenter import views

app_name = "dokumenter"

urlpatterns = [
    path("cv/", views.cv, name="cv"),
    path("cv/tekst/", views.cv_tekst, name="cv_tekst"),
    path("min-konto/slett-dokumenter/", views.slett_dokumenter, name="slett_dokumenter"),
]

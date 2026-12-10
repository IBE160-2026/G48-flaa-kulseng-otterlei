"""URL-ene i analyse (FR-13, FR-14, AD-10, AD-21, AD-22).

Navnerommet er `analyse`. Story 5.3 la til steg 4 (`analyse:brev`), og story
5.7 «Start ny søknad» (`analyse:ny_soknad`). Story 2.2 la til `/`
(`analyse:start`), som sender brukeren til steget sitt, og story 2.4
`/eksempel/<par>/` (`analyse:eksempel`) for eksempelknappene A, B og C i
steg 1. Paret er en bokstav, ikke en ID. Story 3.2 la til steg 2
(`/analyse/`, `analyse:annonse`), og story 3.3 steg 3 (`/resultat/`,
`analyse:resultat`). Story 6.2 la til `/resultat/cv-forbedring/`
(`analyse:cv_forbedring`), som bare tar `POST`, og story 4.6
`/resultat/forklaring/` (`analyse:forklaring`) for «Prøv forklaringen
igjen». Ingen adresse har en ID (AD-10).
"""

from django.urls import path

from analyse import views

app_name = "analyse"

urlpatterns = [
    path("", views.start, name="start"),
    path("eksempel/<str:par>/", views.eksempel, name="eksempel"),
    path("analyse/", views.annonse, name="annonse"),
    path("resultat/", views.resultat, name="resultat"),
    path("resultat/cv-forbedring/", views.cv_forbedring, name="cv_forbedring"),
    path("resultat/forklaring/", views.forklaring, name="forklaring"),
    path("resultat/brev/", views.brev, name="brev"),
    path("ny-soknad/", views.ny_soknad, name="ny_soknad"),
]

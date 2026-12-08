"""URL-ene i analyse (AD-10, AD-21, AD-22).

Navnerommet er `analyse`. Story 5.3 la til steg 4 (`analyse:brev`), og story
5.7 «Start ny søknad» (`analyse:ny_soknad`). Story 2.2 legger til `/`, og
Epic 3 steg 2 og 3. Ingen adresse har en ID (AD-10).
"""

from django.urls import path

from analyse import views

app_name = "analyse"

urlpatterns = [
    path("resultat/brev/", views.brev, name="brev"),
    path("ny-soknad/", views.ny_soknad, name="ny_soknad"),
]

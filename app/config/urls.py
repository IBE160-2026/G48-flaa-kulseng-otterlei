"""URL-ene til appen (AD-21).

Hver app får sitt eget navnerom (`app_name`). Fra story 0.3 viser `/` en
enkel startside i `kjerne` (`kjerne:start`). Story 2.2 erstatter den med
`/` i `analyse/`, som sender brukeren til riktig steg (AD-22). Fra story 1.1
har `kontoer` registreringen, personvernsiden og Min konto.
"""

from django.urls import include, path

urlpatterns = [
    path("", include("kjerne.urls")),
    path("", include("kontoer.urls")),
]

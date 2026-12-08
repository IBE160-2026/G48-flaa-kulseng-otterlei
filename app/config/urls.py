"""URL-ene til appen (AD-21).

Hver app får sitt eget navnerom (`app_name`). Fra story 0.3 viser `/` en
enkel startside i `kjerne` (`kjerne:start`). Story 2.2 erstatter den med
`/` i `analyse/`, som sender brukeren til riktig steg (AD-22). Fra story 1.1
har `kontoer` registreringen, personvernsiden og Min konto. Fra story 5.3
har `analyse` steg 4 (`analyse:brev`), og fra story 7.2 har `eksport`
nedlastingen fra steg 4 (`eksport:brev`).
"""

from django.urls import include, path

urlpatterns = [
    path("", include("kjerne.urls")),
    path("", include("kontoer.urls")),
    path("", include("analyse.urls")),
    path("", include("eksport.urls")),
]

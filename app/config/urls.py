"""URL-ene til appen (AD-21, AD-22).

Hver app får sitt eget navnerom (`app_name`). Fra story 1.1 har `kontoer`
registreringen, personvernsiden og Min konto, og `kjerne` har siden for
dekrypteringsfeil. Fra story 2.2 sender `/` (`analyse:start`) brukeren til
riktig steg (AD-22), og steg 1 er `/cv/` (`dokumenter:cv`). Den enkle
startsiden fra story 0.3 (`kjerne:start`) er fjernet. Fra story 5.3 har
`analyse` steg 4 (`analyse:brev`), og fra story 7.2 har `eksport`
nedlastingen fra steg 4 (`eksport:brev`).
"""

from django.urls import include, path

urlpatterns = [
    path("", include("analyse.urls")),
    path("", include("dokumenter.urls")),
    path("", include("eksport.urls")),
    path("", include("kjerne.urls")),
    path("", include("kontoer.urls")),
]

"""URL-ene i kjerne (AD-9, AD-21).

Den enkle startsiden erstattes av `/` i `analyse/` i story 2.2. Siden for
dekrypteringsfeil er `kjerne:dokumenter_uleselige` (AD-9).
"""

from django.urls import path

from kjerne import views

app_name = "kjerne"

urlpatterns = [
    path("", views.start, name="start"),
    path("dokumenter-kan-ikke-leses/", views.dokumenter_uleselige, name="dokumenter_uleselige"),
]

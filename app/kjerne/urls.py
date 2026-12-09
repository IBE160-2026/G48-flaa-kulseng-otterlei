"""URL-ene i kjerne (AD-9, AD-21).

Siden for dekrypteringsfeil er `kjerne:dokumenter_uleselige` (AD-9). Den
enkle startsiden fra story 0.3 er erstattet av `/` i `analyse/` (story 2.2).
"""

from django.urls import path

from kjerne import views

app_name = "kjerne"

urlpatterns = [
    path("dokumenter-kan-ikke-leses/", views.dokumenter_uleselige, name="dokumenter_uleselige"),
]

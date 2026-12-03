"""URL-ene i kjerne (AD-21): den enkle startsiden til story 2.2 erstatter den."""

from django.urls import path

from kjerne import views

app_name = "kjerne"

urlpatterns = [
    path("", views.start, name="start"),
]

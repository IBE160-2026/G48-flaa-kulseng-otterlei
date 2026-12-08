"""URL-ene i analyse (FR-13, FR-14, AD-10, AD-21, AD-22).

Navnerommet er `analyse`. `/` er `analyse:start`, som sender brukeren til
steget sitt (story 2.2). `/eksempel/<par>/` er `analyse:eksempel`, som
eksempelknappene A, B og C i steg 1 sender til (story 2.4). Paret er en
bokstav, ikke en ID, og ingen adresse har en ID (AD-10).
"""

from django.urls import path

from analyse import views

app_name = "analyse"

urlpatterns = [
    path("", views.start, name="start"),
    path("eksempel/<str:par>/", views.eksempel, name="eksempel"),
]

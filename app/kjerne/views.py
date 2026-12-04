"""Sidene i kjerne (FR-9, UX-DR5, AD-9, AD-21, AD-22).

- `start`: den enkle startsiden med siderammen og testmodus-banneret. Story 2.2
  erstatter den med `/` i `analyse/`, som sender brukeren til riktig steg.
- `dokumenter_uleselige`: siden mellomvaren sender brukeren til når dokumentene
  ikke kan dekrypteres (AD-9). Den leser ikke databasen selv. Knappen for å
  slette dokumentene kommer i story 2.5.
"""

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_safe

from kjerne import meldinger


@require_safe
def start(request: HttpRequest) -> HttpResponse:
    return render(request, "kjerne/start.html")


@require_safe
def dokumenter_uleselige(request: HttpRequest) -> HttpResponse:
    return render(
        request,
        "kjerne/dokumenter_uleselige.html",
        {
            "tittel": meldinger.DOKUMENTER_ULESELIGE_TITTEL,
            "arsak": meldinger.DOKUMENTER_ULESELIGE_ARSAK,
            "rad": meldinger.DOKUMENTER_ULESELIGE_RAD,
        },
    )

"""Den enkle startsiden (FR-9, UX-DR5, AD-21, AD-22).

Viser siderammen med testmodus-banneret før innloggingen finnes. Story 2.2
erstatter siden med `/` i `analyse/`, som sender brukeren til riktig steg.
"""

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_safe


@require_safe
def start(request: HttpRequest) -> HttpResponse:
    return render(request, "kjerne/start.html")

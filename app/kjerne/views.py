"""Sidene i kjerne (AD-9, AD-21).

- `dokumenter_uleselige`: siden mellomvaren sender brukeren til når dokumentene
  ikke kan dekrypteres (AD-9). Den leser ikke databasen selv. Innloggede får
  knappen «Slett mine dokumenter» til bekreftelsessiden i `dokumenter`
  (story 2.5). Malen lenker med URL-navnet, så `kjerne` importerer ikke
  `dokumenter` (AD-2).

Den enkle startsiden fra story 0.3 er erstattet av `/` i `analyse/`, som
sender brukeren til riktig steg (story 2.2, AD-22).
"""

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_safe

from kjerne import meldinger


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

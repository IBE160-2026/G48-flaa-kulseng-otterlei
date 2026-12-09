"""Sidene i kjerne (AD-9, AD-21).

- `dokumenter_uleselige`: siden mellomvaren sender brukeren til når dokumentene
  ikke kan dekrypteres (AD-9). Den leser ikke databasen selv. Innloggede får
  knappen «Slett mine dokumenter» til bekreftelsessiden i `dokumenter`
  (story 2.5). Malen lenker med URL-navnet, så `kjerne` importerer ikke
  `dokumenter` (AD-2).
- `csrf_feil`: siden Django viser når CSRF-nøkkelen i skjemaet er utdatert
  eller mangler (`CSRF_FAILURE_VIEW`, E6 i story 1.2, issue #106). Den
  erstatter Djangos engelske 403-side. Django har allerede logget avvisningen
  (`django.security.csrf`), og `reason` vises aldri til brukeren.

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


def csrf_feil(request: HttpRequest, reason: str = "") -> HttpResponse:
    """Norsk side for CSRF-feil, med status 403 (AD-20).

    Siden bruker base.html, så innloggede får topplinjen. `{% csrf_token %}` i
    «Logg ut» gir en gyldig nøkkel, så utloggingen virker fra denne siden.
    """
    return render(
        request,
        "kjerne/csrf_feil.html",
        {
            "tittel": meldinger.CSRF_FEIL_TITTEL,
            "arsak": meldinger.CSRF_FEIL_ARSAK,
            "rad": meldinger.CSRF_FEIL_RAD,
        },
        status=403,
    )

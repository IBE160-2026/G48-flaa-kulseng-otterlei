"""Sidene i dokumenter (FR-1, FR-2, FR-13, FR-14, AD-2, AD-9, AD-10, AD-20, UX-DR8, UX-DR35).

- `cv`: steg 1 på `/cv/` (story 2.2). `GET` viser opplastingsskjemaet, og
  CV-teksten i et redigerbart felt når brukeren har en CV. `POST` lagrer fila
  med `tjenester.lagre_cv` og sender til `GET /cv/` (Post/Redirect/Get,
  UX-DR35). Feil vises med feilkontrakten: bare `BrukerFeil` fanges, og
  skjemaet vises på nytt med `add_error(None, …)` og status 200 (AD-20).

  En forespørsel over `FILE_UPLOAD_MAX_MEMORY_SIZE` gir ingen fil i
  `request.FILES` (config/settings.py). Den får `FIL_FOR_STOR` her, før
  skjemaet sjekkes, så brukeren ikke får «Velg en PDF- eller TXT-fil.»
  (issue #74).

Viewet godtar `GET`, `HEAD` og `POST`. Metoden sjekkes før innloggingen, så
andre metoder gir 405 også for besøkende.

`login_required` og `never_cache` står på viewet, og data hentes bare med
`request.user`. Adressen har ingen ID (AD-10). Filnavn og innhold havner
aldri i økten, meldinger eller logger (AD-9). `dokumenter` importerer aldri
`ki` eller `analyse` (AD-2).
"""

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from dokumenter.skjemaer import CVOpplastingSkjema
from dokumenter.tjenester import hent_cv, lagre_cv
from kjerne import meldinger
from kjerne.feil import BrukerFeil


def _for_stor(request: HttpRequest) -> bool:
    """Sann når forespørselen er større enn det Django tar imot som fil (#74)."""
    try:
        lengde = int(request.META.get("CONTENT_LENGTH") or 0)
    except ValueError:
        return False
    return lengde > settings.FILE_UPLOAD_MAX_MEMORY_SIZE


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
@login_required
def cv(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        skjema = CVOpplastingSkjema(request.POST, request.FILES)
        if _for_stor(request):
            skjema.add_error(None, meldinger.FIL_FOR_STOR)
            # Brukeren valgte en fil, men den kom aldri fram. Feltet skal
            # derfor ikke også få «Velg en PDF- eller TXT-fil.».
            skjema.errors.pop("fil", None)
        elif skjema.is_valid():
            fil = skjema.cleaned_data["fil"]
            try:
                lagre_cv(request.user, fil.name, fil.read())
            except BrukerFeil as feil:
                skjema.add_error(None, feil.melding)
            else:
                return redirect("dokumenter:cv")
    else:
        skjema = CVOpplastingSkjema()

    return render(
        request,
        "dokumenter/cv.html",
        {
            "skjema": skjema,
            "cv": hent_cv(request.user),
            # Steg 2 (`/analyse/`) finnes ikke før Epic 3. Til da er bare
            # steg 1 en del av fremdriftslinjen brukeren kan nå.
            "aktivt_steg": 1,
            "siste_steg": 1,
        },
    )

"""Sidene i analyse (FR-13, FR-14, AD-2, AD-10, AD-22, UX-DR35).

- `start`: `/` (story 2.2). Besøkende sendes til Logg inn med `next`
  (`login_required`). Innloggede sendes til steget sitt: steg 1 (`/cv/`) når
  `siste_steg` er 1 eller 2, ellers stien for steget i
  `kjerne.fremdrift.STEG`. Viewet viser ingen side selv.

`/` erstatter den enkle startsiden fra story 0.3. Steget regnes bare ut i
`tjenester.siste_steg` (AD-22). Views importerer aldri `ki` (AD-2).
"""

from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from analyse.tjenester import siste_steg
from kjerne.fremdrift import STEG


@never_cache
@require_safe
@login_required
def start(request: HttpRequest) -> HttpResponse:
    steg = siste_steg(request.user)
    if steg <= 2:
        # Steg 2 finnes ikke før Epic 3. Med CV står brukeren i steg 1 med
        # teksten synlig (EXPERIENCE.md).
        return redirect("dokumenter:cv")
    return redirect(STEG[steg - 1].sti)

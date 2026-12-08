"""Sidene i analyse (FR-13, FR-14, AD-2, AD-10, AD-22, UX-DR35).

- `start`: `/` (story 2.2). Besøkende sendes til Logg inn med `next`
  (`login_required`). Innloggede sendes til steget sitt: steg 1 (`/cv/`) når
  `siste_steg` er 1 eller 2, ellers stien for steget i
  `kjerne.fremdrift.STEG`. Viewet viser ingen side selv.
- `eksempel`: `POST /eksempel/<par>/` (story 2.4, FR-10). Eksempelknappene
  A, B og C i steg 1. Lagrer CV-en til paret med
  `tjenester.bruk_eksempelpar` og sender til `/cv/` (Post/Redirect/Get,
  UX-DR35), der teksten vises. Et par som ikke er i
  `tjenester.eksempelpar_i_testmodus()` (KI-modus, D eller ukjent), gir 404,
  og ingenting lagres (AD-14). Metoden sjekkes før innloggingen, så andre
  metoder gir 405 også for besøkende.

`/` erstatter den enkle startsiden fra story 0.3. Steget regnes bare ut i
`tjenester.siste_steg` (AD-22). Views importerer aldri `ki` (AD-2).
"""

from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST, require_safe

from analyse.tjenester import bruk_eksempelpar, eksempelpar_i_testmodus, siste_steg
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


@never_cache
@require_POST
@login_required
def eksempel(request: HttpRequest, par: str) -> HttpResponse:
    if par not in eksempelpar_i_testmodus():
        raise Http404
    bruk_eksempelpar(request.user, par)
    return redirect("dokumenter:cv")

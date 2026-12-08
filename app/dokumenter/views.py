"""Sidene i dokumenter (FR-1, FR-2, FR-13, FR-14, AD-2, AD-9, AD-10, AD-20, UX-DR8, UX-DR9, UX-DR11, UX-DR35).

- `cv`: steg 1 på `/cv/` (story 2.2 og 2.3). Steget har to tilstander, med
  én synlig form hver, som heter `skjema` i konteksten. Da virker
  feiloppsummeringen i `base.html` uendret (#63 B8b).
  - Opplasting: uten CV, eller med `?ny=1` («Last opp ny»). Viser
    `CVOpplastingSkjema`, og «Tilbake» til `/cv/` når brukeren har en CV.
    Varselet «Dette erstatter analysen og utkastet du har nå.» står under
    innledningen når en `Analyse` finnes (UX-DR11), fordi både opplastingen
    og eksempelknappene (story 2.4) erstatter CV-en.
    Den lagrede CV-en slettes først når en ny fil er lastet opp.
  - Lagret CV: «Vil du bruke <filnavn>?» med CV-teksten i `CVTekstSkjema`,
    som sendes til `cv_tekst`. Varselet «Dette erstatter analysen og
    utkastet du har nå.» står over knappene når en `Analyse` finnes (UX-DR11).

  `POST` lagrer fila med `tjenester.lagre_cv` og sender til `GET /cv/`
  (Post/Redirect/Get, UX-DR35). En forespørsel over
  `FILE_UPLOAD_MAX_MEMORY_SIZE` gir ingen fil i `request.FILES`
  (config/settings.py). Den får `FIL_FOR_STOR` her, før skjemaet sjekkes, så
  brukeren ikke får «Velg en PDF- eller TXT-fil.» (issue #74).
- `cv_tekst`: `POST /cv/tekst/` (story 2.3). Lagrer den rettede teksten med
  `tjenester.lagre_cv_tekst` og sender til `/cv/` med «CV-teksten er
  lagret.» (Post/Redirect/Get). Uten CV sendes brukeren til `/cv/`, og
  ingenting lagres. Steg 2 finnes ikke før Epic 3, så til da blir
  «Bruk denne og gå videre» stående i steg 1.

Feil vises med feilkontrakten: bare `BrukerFeil` fanges, og skjemaet vises
på nytt med `add_error(None, …)` og status 200, med brukerens tekst i
feltet (AD-20). Metoden sjekkes før innloggingen, så andre metoder gir 405
også for besøkende.

`login_required` og `never_cache` står på viewene, og data hentes bare med
`request.user`. Adressene har ingen ID (AD-10). Filnavn og innhold havner
aldri i økten, meldinger, logger eller adresser (AD-9). `dokumenter`
importerer aldri `ki` eller `analyse` (AD-2).
"""

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST

from dokumenter.skjemaer import CVOpplastingSkjema, CVTekstSkjema
from dokumenter.tjenester import har_analyse, hent_cv, lagre_cv, lagre_cv_tekst
from kjerne import meldinger
from kjerne.feil import BrukerFeil


def _for_stor(request: HttpRequest) -> bool:
    """Sann når forespørselen er større enn det Django tar imot som fil (#74)."""
    try:
        lengde = int(request.META.get("CONTENT_LENGTH") or 0)
    except ValueError:
        return False
    return lengde > settings.FILE_UPLOAD_MAX_MEMORY_SIZE


def _vis_steg_1(request: HttpRequest, skjema, cv) -> HttpResponse:
    """Steg 1 med ett skjema. `CVTekstSkjema` gir tilstanden med lagret CV."""
    tekst_tilstand = isinstance(skjema, CVTekstSkjema)
    return render(
        request,
        "dokumenter/cv.html",
        {
            "skjema": skjema,
            "cv": cv,
            "tekst_tilstand": tekst_tilstand,
            "har_analyse": cv is not None and har_analyse(cv),
            "analysen_erstattes": meldinger.ANALYSEN_ERSTATTES,
            # Steg 2 (`/analyse/`) finnes ikke før Epic 3. Til da er bare
            # steg 1 en del av fremdriftslinjen brukeren kan nå.
            "aktivt_steg": 1,
            "siste_steg": 1,
        },
    )


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
@login_required
def cv(request: HttpRequest) -> HttpResponse:
    # CV-en hentes først når siden vises. En opplasting skal virke også når
    # den gamle CV-en ikke kan dekrypteres (`lagre_cv` sletter med `.only("pk")`).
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
        return _vis_steg_1(request, skjema, hent_cv(request.user))

    cv = hent_cv(request.user)
    if cv is None or "ny" in request.GET:
        skjema = CVOpplastingSkjema()
    else:
        skjema = CVTekstSkjema(initial={"tekst": cv.tekst})
    return _vis_steg_1(request, skjema, cv)


@never_cache
@require_POST
@login_required
def cv_tekst(request: HttpRequest) -> HttpResponse:
    cv = hent_cv(request.user)
    if cv is None:
        return redirect("dokumenter:cv")

    skjema = CVTekstSkjema(request.POST)
    if skjema.is_valid():
        try:
            lagre_cv_tekst(request.user, skjema.cleaned_data["tekst"])
        except BrukerFeil as feil:
            skjema.add_error(None, feil.melding)
        else:
            messages.success(request, meldinger.CV_TEKST_LAGRET)
            return redirect("dokumenter:cv")

    return _vis_steg_1(request, skjema, cv)

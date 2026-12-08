"""Sidene i analyse (FR-6, FR-7, FR-13, FR-14, FR-16, NFR-4, AD-2, AD-8, AD-10, AD-15, AD-22, UX-DR35).

- `start`: `/` (story 2.2). Besøkende sendes til Logg inn med `next`
  (`login_required`). Innloggede sendes til steget sitt: steg 1 (`/cv/`) når
  `siste_steg` er 1 eller 2, ellers stien for steget i
  `kjerne.fremdrift.STEG`. Viewet viser ingen side selv, og erstatter den
  enkle startsiden fra story 0.3.
- `brev`: steg 4 (`/resultat/brev/`, story 5.3). Viser brevet til
  `request.user` med fremdriftslinjen på steg 4, KI-varselet, ✓-merket og
  brevkortet. Fullt utkast vises som avsnitt og kun forslag som punktliste,
  ut fra `Brev.svarform` (AD-8). Uten `Brev` sendes brukeren til det siste
  steget som kan nås (`siste_steg`, AD-22). Adressen har ingen ID (AD-10).
  `nytt_brev` er et engangsflagg i økten som story 5.4 setter etter at
  brevet er lagret. Er det satt, skaleres ✓-merket inn én gang. Brevteksten
  legges aldri i økten. Til story 5.4 godtar viewet bare `GET` og `HEAD`.
  Fra story 5.5 står brevet i et tekstfelt (`brevtekst`). Endringene der
  sendes ikke til viewet og lagres aldri (AD-10, AD-22). Tekstene til
  kopieringsknappen (story 7.1) kommer fra `kjerne/meldinger.py`.
  Fra story 7.2 bygges konteksten av `tjenester.steg4_kontekst`, som også
  eksporten i `eksport.views` bruker. Tekstfeltet ligger i skjemaet som
  sender det til eksporten (`eksport:brev`), ikke til dette viewet.
- `ny_soknad`: «Start ny søknad» (`/ny-soknad/`, story 5.7, FR-16,
  UX-DR25). `GET` og `HEAD` viser bekreftelsen og sletter ingenting. Uten
  `Analyse` sendes brukeren til det siste steget som kan nås (AD-22). `POST`
  sletter analysen med brevet og CV-forslagene (`slett_analyse`), beholder
  CV-en og sender alltid til steg 1, også når det ikke var noe å slette, så
  et dobbelt trykk ikke gir feil. Ingen melding etterpå. Metoden sjekkes før
  innloggingen, som i `kontoer.views.slett_konto`.

Views kaller bare tjenestene i `analyse/tjenester.py` (AD-2). I tillegg
bruker de stiene til stegene i `kjerne.fremdrift.STEG`, som er konstanter og
ikke henter data.
"""

from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from analyse import tjenester
from kjerne.fremdrift import STEG


@never_cache
@require_safe
@login_required
def start(request: HttpRequest) -> HttpResponse:
    steg = tjenester.siste_steg(request.user)
    if steg <= 2:
        # Steg 2 finnes ikke før Epic 3. Med CV står brukeren i steg 1 med
        # teksten synlig (EXPERIENCE.md).
        return redirect("dokumenter:cv")
    return redirect(STEG[steg - 1].sti)


@never_cache
@login_required
@require_safe
def brev(request: HttpRequest) -> HttpResponse:
    funnet = tjenester.hent_brev(request.user)
    if funnet is None:
        return redirect(tjenester.sti_til_siste_steg(request.user))
    nytt_brev = request.session.pop("nytt_brev", False)
    return render(
        request,
        "analyse/brev.html",
        tjenester.steg4_kontekst(funnet, nytt_brev=nytt_brev),
    )


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
@login_required
def ny_soknad(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        tjenester.slett_analyse(request.user)
        return redirect(STEG[0].sti)
    # Steg 3 og 4 betyr at `Analyse` finnes (AD-22).
    steg = tjenester.siste_steg(request.user)
    sti = STEG[steg - 1].sti
    if steg < 3:
        return redirect(sti)
    return render(request, "analyse/ny_soknad.html", {"avbryt_url": sti})

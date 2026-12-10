"""Sidene i analyse (FR-6, FR-7, FR-13, FR-14, FR-16, FR-21, NFR-4, AD-2, AD-8, AD-10, AD-15, AD-22, UX-DR35).

- `start`: `/` (story 2.2). Besøkende sendes til Logg inn med `next`
  (`login_required`). Innloggede sendes til steget sitt: steg 1 (`/cv/`) når
  `siste_steg` er 1 eller 2, ellers stien for steget i
  `kjerne.fremdrift.STEG`. Viewet viser ingen side selv, og erstatter den
  enkle startsiden fra story 0.3.
- `eksempel`: `POST /eksempel/<par>/` (story 2.4, FR-10). Eksempelknappene
  A, B og C i steg 1. Lagrer CV-en til paret med
  `tjenester.bruk_eksempelpar` og sender til `/cv/` (Post/Redirect/Get,
  UX-DR35), der teksten vises. Et par som ikke er i
  `tjenester.eksempelpar_i_testmodus()` (KI-modus, D eller ukjent), gir 404,
  og ingenting lagres (AD-14). Metoden sjekkes før innloggingen, så andre
  metoder gir 405 også for besøkende.
- `annonse`: steg 2 (`/analyse/`, story 3.2, FR-3, FR-4). Uten CV sendes
  brukeren til det siste steget som kan nås (steg 1, AD-22). `GET` viser
  skjemaet med startverdiene fra `tjenester.steg2_startverdier`. Et gyldig
  `POST` kjører analysen med `tjenester.kjor_analyse` og sender til steg 3
  (Post/Redirect/Get, story 3.3, UX-DR35), så tilbakeknappen ikke kjører den
  på nytt. Et ugyldig skjema vises på nytt med status 200, og analysen som
  finnes, beholdes. Feiler KI-kallet (story 4.2), står meldingen fra
  `BrukerFeil` i feiloppsummeringen med `skjema.add_error(None, ...)`, og
  steg 2 vises på nytt på samme måte (AD-20). Annonsen legges aldri i økten, i adressen eller i
  meldinger (AD-10). Metoden sjekkes før innloggingen.
- `resultat`: steg 3 (`/resultat/`, story 3.3, FR-19, FR-20, UX-DR17). Viser
  nøkkelordkortet og kortet «Hvordan vil du ha søknaden?» (story 5.4) fra
  `tjenester.steg3_kontekst`. Uten `Analyse` sendes brukeren til det siste
  steget som kan nås (AD-22). Fra story 4.2 står KI-varselet og gap-analysen
  over nøkkelordkortet. Godtar bare `GET` og `HEAD`. «Prøv eksempel A» (story
  4.3) sender til `eksempel`, og «Lag søknad» sender skjemaet til `brev`.
- `cv_forbedring`: `POST /resultat/cv-forbedring/` (story 6.2, FR-18,
  UX-DR18, UX-DR35). Lager CV-forslagene med `tjenester.lag_cv_forbedring`
  og sender til steg 3 (Post/Redirect/Get), så tilbakeknappen ikke gir et
  nytt KI-kall. Uten `Analyse`, eller når analysen ble byttet ut mens
  KI-kallet gikk, sendes brukeren til det siste steget som kan nås (AD-22).
  Feiler KI-kallet, vises steg 3 på nytt med status 200 og meldingen fra
  `BrukerFeil` i feiloppsummeringen. Feilen legges på et bundet
  `BrevSkjema` med valgene fra kortet «Hvordan vil du ha søknaden?» (story
  5.4) med `skjema.add_error(None, ...)`, som feiloppsummeringen i `base.html` leser
  (AD-20). Etter en feil står brukeren på denne adressen, så et `GET` (for
  eksempel Enter i adressefeltet) sender til `/resultat/` i stedet for å gi
  405 (gjennomgangen av 6.2). Etter et vellykket kall går omdirigeringen til
  `/resultat/#cv-forslag-tittel`, så siden hopper til kortet med forslagene,
  og `static/js/skjema.js` gir ikke fokus til h1 (Ole 2026-12-09). Metoden
  sjekkes før innloggingen.
- `forklaring`: `POST /resultat/forklaring/` (story 4.6, FR-21, UX-DR31,
  UX-DR35). «Prøv forklaringen igjen» kjører bare KI-forklaringen av
  nøkkelordene på nytt med `tjenester.lag_forklaring` og sender til steg 3
  (Post/Redirect/Get). Viewet er bygd som `cv_forbedring`: uten `Analyse`,
  uten en forklaring som feilet, eller når analysen ble byttet ut mens
  kallet gikk, sendes brukeren til det siste steget som kan nås. Feiler kallet, vises steg 3 på nytt med status
  200 og meldingen i feiloppsummeringen, og meldingen «Forklaringen kunne
  ikke lages» og knappen står fortsatt der (AD-20). `GET` sender til
  `/resultat/`. Etter et vellykket kall går omdirigeringen til
  `/resultat/#nokkelord-tittel`, der forklaringen står. Metoden sjekkes før
  innloggingen.
- `brev`: steg 4 (`/resultat/brev/`, story 5.3). Viser brevet til
  `request.user` med fremdriftslinjen på steg 4, KI-varselet, ✓-merket og
  brevkortet. Fullt utkast vises som avsnitt og kun forslag som punktliste,
  ut fra `Brev.svarform` (AD-8). Uten `Brev` sendes brukeren til det siste
  steget som kan nås (`siste_steg`, AD-22). Adressen har ingen ID (AD-10).
  `nytt_brev` er et engangsflagg i økten som story 5.4 setter etter at
  brevet er lagret. Er det satt, skaleres ✓-merket inn én gang. Brevteksten
  legges aldri i økten.
  Fra story 5.4 tar viewet også `POST` fra kortet i steg 3 («Lag søknad»).
  Et gyldig `BrevSkjema` gir `tjenester.lag_brev`, flagget `nytt_brev` og
  viderekobling til steg 4 (Post/Redirect/Get, UX-DR35). Et ugyldig skjema
  eller en `BrukerFeil` (KI-feil, låsen, egen CV i testmodus) viser steg 3
  på nytt med status 200, valgene og meldingen i feiloppsummeringen
  (`skjema.add_error(None, feil.melding)`, AD-20). Uten `Analyse` sendes
  brukeren til det siste steget som kan nås. Metoden sjekkes før
  innloggingen.
  Fra story 5.5 står brevet i et tekstfelt (`brevtekst`). Endringene der
  sendes ikke til viewet og lagres aldri (AD-10, AD-22). Tekstene til
  kopieringsknappen (story 7.1) kommer fra `kjerne/meldinger.py`.
  Fra story 7.2 bygges konteksten av `tjenester.steg4_kontekst`, som også
  eksporten i `eksport.views` bruker. Tekstfeltet ligger i skjemaet som
  sender det til eksporten (`eksport:brev`), ikke til dette viewet.
  Fra story 5.6 tar viewet også `POST` fra «Lag nytt brev» i steg 4
  (UX-DR24). Det skjulte feltet `fra` sier om skjemaet kom fra steg 3 eller
  steg 4. Andre verdier, eller ingen, gir 400 uten KI-kall. Et ugyldig
  skjema eller en `BrukerFeil` fra steg 4 viser steg 4 på nytt med status
  200: det gamle brevet, valgene og meldingen i feiloppsummeringen, med
  `<details>` åpent. Fra steg 3 vises steg 3 som før.
- `ny_soknad`: «Start ny søknad» (`/ny-soknad/`, story 5.7, FR-16,
  UX-DR25). `GET` og `HEAD` viser bekreftelsen og sletter ingenting. Uten
  `Analyse` sendes brukeren til det siste steget som kan nås (AD-22). `POST`
  sletter analysen med brevet og CV-forslagene (`slett_analyse`), beholder
  CV-en og sender alltid til steg 1, også når det ikke var noe å slette, så
  et dobbelt trykk ikke gir feil. Ingen melding etterpå. Metoden sjekkes før
  innloggingen, som i `kontoer.views.slett_konto`.

Views kaller bare tjenestene i `analyse/tjenester.py` (AD-2), og steg 2
og 3 bruker skjemaene i `analyse/forms.py`. Views importerer aldri `ki`.
I tillegg bruker de stiene til stegene i `kjerne.fremdrift.STEG`, som er
konstanter og ikke henter data.
"""

from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpRequest, HttpResponse, HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from analyse import tjenester
from analyse.forms import FRA_STEG4, AnnonseSkjema, BrevSkjema
from kjerne.feil import BrukerFeil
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
@require_POST
@login_required
def eksempel(request: HttpRequest, par: str) -> HttpResponse:
    if par not in tjenester.eksempelpar_i_testmodus():
        raise Http404
    tjenester.bruk_eksempelpar(request.user, par)
    return redirect("dokumenter:cv")


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
@login_required
def annonse(request: HttpRequest) -> HttpResponse:
    steg = tjenester.siste_steg(request.user)
    if steg < 2:
        return redirect(STEG[steg - 1].sti)
    if request.method == "POST":
        skjema = AnnonseSkjema(request.POST)
        if skjema.is_valid():
            data = skjema.cleaned_data
            try:
                analyse = tjenester.kjor_analyse(
                    request.user, data["annonse"], data["sprak"], data["onskede_nokkelord"]
                )
            except BrukerFeil as feil:
                # KI feilet eller låsen var opptatt: steg 2 på nytt med
                # annonsen i feltet, og analysen fra før beholdes (story 4.2).
                skjema.add_error(None, feil.melding)
            else:
                if analyse is None:
                    return redirect(tjenester.sti_til_siste_steg(request.user))
                return redirect(STEG[2].sti)
    else:
        skjema = AnnonseSkjema(initial=tjenester.steg2_startverdier(request.user))
    return render(request, "analyse/annonse.html", tjenester.steg2_kontekst(skjema, steg))


@never_cache
@require_safe
@login_required
def resultat(request: HttpRequest) -> HttpResponse:
    kontekst = tjenester.steg3_kontekst(request.user)
    if kontekst is None:
        return redirect(tjenester.sti_til_siste_steg(request.user))
    return render(request, "analyse/resultat.html", kontekst)


# id-en på overskriften i kortet «Forslag til CV-en» i analyse/resultat.html.
CV_FORSLAG_ANKER = "cv-forslag-tittel"


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
@login_required
def cv_forbedring(request: HttpRequest) -> HttpResponse:
    if request.method != "POST":
        return redirect(STEG[2].sti)
    try:
        forbedring = tjenester.lag_cv_forbedring(request.user)
    except BrukerFeil as feil:
        return _steg3_med_feil(request, feil.melding)
    if forbedring is None:
        return redirect(tjenester.sti_til_siste_steg(request.user))
    return redirect(f"{STEG[2].sti}#{CV_FORSLAG_ANKER}")


def _steg3_med_feil(request: HttpRequest, melding: str) -> HttpResponse:
    """Steg 3 med status 200 og `melding` i feiloppsummeringen (AD-20)."""
    kontekst = tjenester.steg3_kontekst(request.user)
    if kontekst is None:
        return redirect(tjenester.sti_til_siste_steg(request.user))
    # Feilen legges på BrevSkjema, som feiloppsummeringen leser, så kortet
    # «Hvordan vil du ha søknaden?» står med de samme valgene (story 5.4).
    # Bundet og validert, så add_error kan brukes.
    valg = kontekst["skjema"]
    skjema = BrevSkjema(data={navn: valg[navn].value() for navn in ("svarform", "tone", "fra")})
    skjema.is_valid()
    skjema.add_error(None, melding)
    return render(request, "analyse/resultat.html", {**kontekst, "skjema": skjema})


# id-en på overskriften i nøkkelordkortet, der forklaringen står.
NOKKELORD_ANKER = "nokkelord-tittel"


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
@login_required
def forklaring(request: HttpRequest) -> HttpResponse:
    if request.method != "POST":
        return redirect(STEG[2].sti)
    try:
        analyse = tjenester.lag_forklaring(request.user)
    except BrukerFeil as feil:
        return _steg3_med_feil(request, feil.melding)
    if analyse is None:
        return redirect(tjenester.sti_til_siste_steg(request.user))
    return redirect(f"{STEG[2].sti}#{NOKKELORD_ANKER}")


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
@login_required
def brev(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        return _lag_brev(request)
    funnet = tjenester.hent_brev(request.user)
    if funnet is None:
        return redirect(tjenester.sti_til_siste_steg(request.user))
    nytt_brev = request.session.pop("nytt_brev", False)
    return render(
        request,
        "analyse/brev.html",
        tjenester.steg4_kontekst(funnet, nytt_brev=nytt_brev),
    )


def _lag_brev(request: HttpRequest) -> HttpResponse:
    """«Lag søknad» fra steg 3 og «Lag nytt brev» fra steg 4 (story 5.4 og 5.6, UX-DR35, AD-20)."""
    skjema = BrevSkjema(request.POST)
    # Valideringen kaller ikke KI. Skjemaene i appen sender alltid steg3 eller
    # steg4, så en annen verdi er en forespørsel laget for hånd (spec-en for 5.6).
    gyldig = skjema.is_valid()
    if skjema.has_error("fra"):
        return HttpResponseBadRequest()
    if gyldig:
        data = skjema.cleaned_data
        try:
            nytt = tjenester.lag_brev(request.user, data["tone"], data["svarform"])
        except BrukerFeil as feil:
            skjema.add_error(None, feil.melding)
        else:
            if nytt is None:
                return redirect(tjenester.sti_til_siste_steg(request.user))
            request.session["nytt_brev"] = True
            return redirect("analyse:brev")
    if skjema.cleaned_data["fra"] == FRA_STEG4:
        funnet = tjenester.hent_brev(request.user)
        if funnet is None:
            return redirect(tjenester.sti_til_siste_steg(request.user))
        return render(
            request,
            "analyse/brev.html",
            tjenester.steg4_kontekst(funnet, skjema=skjema, nytt_brev_skjema=skjema),
        )
    kontekst = tjenester.steg3_kontekst(request.user, skjema)
    if kontekst is None:
        return redirect(tjenester.sti_til_siste_steg(request.user))
    return render(request, "analyse/resultat.html", kontekst)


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

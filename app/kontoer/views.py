"""Sidene i kontoer (FR-12, FR-13, FR-14, NFR-3, NFR-4, AD-2, AD-5, AD-10, AD-11, AD-20).

- `registrer`: skjemaet for å lage en konto. Vellykket registrering lager
  kontoen, logger inn og sender til Min konto. Feil vises med feilkontrakten
  (`form.add_error`, status 200, AD-20). Den som er logget inn, sendes rett
  til Min konto.
- `personvern`: personvernsiden, åpen uten innlogging. Teksten står bare i
  maldelen `templates/kontoer/personvern.html` (AD-5, AD-15).
- `min_konto`: en enkel side som viser e-posten til den som er logget inn
  (beslutning i spec-en for story 1.1). Story 1.3 legger til personverntekst.
  Uten innlogging sender `login_required` til Logg inn (`LOGIN_URL`) med
  `next` (FR-14).
- `logg_inn`: Djangos `LoginView` med `InnloggingSkjema`. Feil gir status
  200 og `INNLOGGING_FEILET` i feiloppsummeringen. Etter innlogging går
  brukeren til `next` hvis adressen er trygg, ellers til Min konto
  (`LOGIN_REDIRECT_URL`). Den som er logget inn, sendes rett videre.
  `LoginView` har `never_cache`, så tilbakeknappen ikke viser siden fra
  hurtigbufferen (FR-13).
- `logg_ut`: Djangos `LogoutView`, som bare godtar `POST` og sender til
  Logg inn (`LOGOUT_REDIRECT_URL`, FR-13).

Registreringen og innloggingen bruker Djangos skjemaer og views direkte,
som er unntaket fra regelen om at skriving går gjennom `tjenester.py`.
Kontoer importerer ingen andre apper enn kjerne (AD-2).
"""

from urllib.parse import urlsplit

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.db import IntegrityError, transaction
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from kjerne import meldinger
from kontoer.skjemaer import InnloggingSkjema, RegistreringSkjema


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
def registrer(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("kontoer:min_konto")

    if request.method == "POST":
        skjema = RegistreringSkjema(request.POST)
        if skjema.is_valid():
            try:
                with transaction.atomic():
                    bruker = skjema.save()
            except IntegrityError:
                # En annen forespørsel registrerte samme e-post samtidig.
                skjema.add_error("email", meldinger.BRUKER_FINNES)
            else:
                login(request, bruker)
                return redirect("kontoer:min_konto")
    else:
        skjema = RegistreringSkjema()

    return render(request, "kontoer/registrer.html", {"skjema": skjema})


@require_safe
def personvern(request: HttpRequest) -> HttpResponse:
    return render(request, "kontoer/personvern_side.html")


@never_cache
@login_required
@require_safe
def min_konto(request: HttpRequest) -> HttpResponse:
    return render(request, "kontoer/min_konto.html")


@method_decorator(require_http_methods(["GET", "HEAD", "POST"]), name="dispatch")
class LoggInnView(LoginView):
    template_name = "kontoer/logg_inn.html"
    authentication_form = InnloggingSkjema
    redirect_authenticated_user = True

    def get_redirect_url(self, request=None):
        url = super().get_redirect_url(request)
        # next til Logg inn selv ville gitt en evig løkke for den som er logget
        # inn (ValueError i LoginView), så da brukes LOGIN_REDIRECT_URL.
        if url and urlsplit(url).path == (request or self.request).path:
            return ""
        return url

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # base.html leser feilene fra skjema, mens LoginView kaller det form.
        context["skjema"] = context["form"]
        return context


logg_inn = LoggInnView.as_view()
logg_ut = LogoutView.as_view()

"""Sidene i kontoer (FR-12, FR-13, FR-14, FR-17, NFR-3, NFR-4, AD-2, AD-5, AD-10, AD-11, AD-20).

- `registrer`: skjemaet for å lage en konto. Vellykket registrering lager
  kontoen, logger inn og sender til `/` (`LOGIN_REDIRECT_URL`), som sender
  videre til steget brukeren står i (story 2.2). Feil vises med
  feilkontrakten (`form.add_error`, status 200, AD-20). Den som er logget
  inn, sendes rett til `/`.
- `personvern`: personvernsiden, åpen uten innlogging. Teksten står bare i
  maldelen `templates/kontoer/personvern.html` (AD-5, AD-15).
- `min_konto`: viser e-posten til den som er logget inn (story 1.1) og
  personverntekst fra maldelen `kontoer/personvern.html` (story 1.3).
  Uten innlogging sender `login_required` til Logg inn (`LOGIN_URL`) med
  `next` (FR-14).
- `logg_inn`: Djangos `LoginView` med `InnloggingSkjema`. Feil gir status
  200 og `INNLOGGING_FEILET` i feiloppsummeringen. Etter innlogging går
  brukeren til `next` hvis adressen er trygg, ellers til `/`
  (`LOGIN_REDIRECT_URL`, story 2.2). Den som er logget inn, sendes rett videre.
  `LoginView` har `never_cache`, så tilbakeknappen ikke viser siden fra
  hurtigbufferen (FR-13).
- `logg_ut`: Djangos `LogoutView`, som bare godtar `POST` og sender til
  Logg inn (`LOGOUT_REDIRECT_URL`, FR-13).
- `slett_konto`: bekreftelsessiden for å slette kontoen (story 1.4, FR-17).
  `GET` viser siden og sletter ingenting. `POST` sletter kontoen til
  `request.user` med `tjenester.slett_konto`, legger inn `KONTO_SLETTET`
  etter utloggingen og sender til Logg inn. Adressen har ingen ID
  (AD-10).

Registreringen og innloggingen bruker Djangos skjemaer og views direkte,
som er unntaket fra regelen om at skriving går gjennom `tjenester.py`.
Kontoer importerer ingen andre apper enn kjerne (AD-2).
"""

from urllib.parse import urlsplit

from django.conf import settings
from django.contrib import messages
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
from kontoer import tjenester
from kontoer.skjemaer import InnloggingSkjema, RegistreringSkjema


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
def registrer(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect(settings.LOGIN_REDIRECT_URL)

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
                return redirect(settings.LOGIN_REDIRECT_URL)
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


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
@login_required
def slett_konto(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        tjenester.slett_konto(request)
        # Etter utloggingen: FallbackStorage bruker økten når kaka blir for
        # stor, og utloggingen tømmer økten (AD-20).
        messages.success(request, meldinger.KONTO_SLETTET)
        return redirect("kontoer:logg_inn")
    return render(request, "kontoer/slett_konto.html")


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

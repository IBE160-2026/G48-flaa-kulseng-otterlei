"""Mellomvaren i kjerne (FR-13, UX-DR34, AD-9, AD-10, AD-20).

`UtloptOktMellomvare`: når nettleseren sender en øktkake (`sessionid`) som
ikke finnes i databasen eller er utløpt, og svaret sender brukeren til
Logg inn, legges meldingen «Du ble logget ut. …» (`OKT_UTLOPT`) inn. Det må
skje på den første forespørselen, fordi `SessionMiddleware` sletter kaka i
det svaret, så innloggingssiden ser den aldri. Meldingen lagres i kaka for
meldinger, ikke i økten. Uten øktkake, og etter vanlig utlogging (som
sletter kaka), kommer ingen melding. Mellomvaren står rett etter
`MessageMiddleware`. Det første svaret med en død øktkake bruker opp
signalet, så sender ikke det svaret til Logg inn (for eksempel personvernsiden),
kommer meldingen aldri. Og fordi økten lastes ved hver forespørsel med
øktkake, får de svarene `Vary: Cookie`. Begge deler er godtatt.

`DekrypteringsfeilMellomvare`: kaster et view `kjerne.feil.Dekrypteringsfeil`,
fordi dokumentene er lagret med en annen `KRYPTERINGSNOKKEL` enn den appen
har nå, sendes brukeren til siden som forklarer at dokumentene ikke kan
leses. Mellomvaren står sist i `MIDDLEWARE`, så den får unntaket først.
"""

from collections.abc import Callable

from django.conf import settings
from django.contrib import messages
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import resolve_url
from django.urls import reverse

from kjerne import meldinger
from kjerne.feil import Dekrypteringsfeil


# Sider der en død økt er ventet, så meldingen om utløpt økt ville vært feil.
SIDER_UTEN_MELDING = ("kontoer:logg_ut", "kontoer:slett_konto")


class UtloptOktMellomvare:
    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        utlopt = self._okten_er_utlopt(request)
        svar = self.get_response(request)
        if utlopt and svar.status_code == 302 and not self._utlogging(request):
            til = svar.get("Location", "")
            if til.startswith(resolve_url(settings.LOGIN_URL)):
                messages.info(request, meldinger.OKT_UTLOPT)
        return svar

    @staticmethod
    def _okten_er_utlopt(request: HttpRequest) -> bool:
        if not request.COOKIES.get(settings.SESSION_COOKIE_NAME):
            return False
        # Å lese økten får den lastet. Finnes den ikke, eller er den utløpt,
        # setter Django session_key til None. Kan innholdet ikke dekodes (for
        # eksempel etter ny SECRET_KEY), blir økten tom, men beholder nøkkelen.
        # Django lagrer aldri en tom økt, så en tom økt med kake er død.
        request.session.get("_ingen_nokkel")
        return request.session.session_key is None or not request.session.keys()

    @staticmethod
    def _utlogging(request: HttpRequest) -> bool:
        # Den som selv trykker «Logg ut», skal ikke få beskjed om at
        # økten utløp (Ole i #101).
        treff = getattr(request, "resolver_match", None)
        return treff is not None and treff.view_name in SIDER_UTEN_MELDING


class DekrypteringsfeilMellomvare:
    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        return self.get_response(request)

    def process_exception(self, request: HttpRequest, exception: Exception) -> HttpResponse | None:
        if isinstance(exception, Dekrypteringsfeil):
            return HttpResponseRedirect(reverse("kjerne:dokumenter_uleselige"))
        return None

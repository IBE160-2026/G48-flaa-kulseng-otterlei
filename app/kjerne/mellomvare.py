"""Mellomvare som fanger dekrypteringsfeil (AD-9).

Kaster et view `kjerne.feil.Dekrypteringsfeil`, fordi dokumentene er lagret
med en annen `KRYPTERINGSNOKKEL` enn den appen har nå, sendes brukeren til
siden som forklarer at dokumentene ikke kan leses. Mellomvaren står sist i
`MIDDLEWARE`, så den får unntaket først.
"""

from collections.abc import Callable

from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.urls import reverse

from kjerne.feil import Dekrypteringsfeil


class DekrypteringsfeilMellomvare:
    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        return self.get_response(request)

    def process_exception(self, request: HttpRequest, exception: Exception) -> HttpResponse | None:
        if isinstance(exception, Dekrypteringsfeil):
            return HttpResponseRedirect(reverse("kjerne:dokumenter_uleselige"))
        return None

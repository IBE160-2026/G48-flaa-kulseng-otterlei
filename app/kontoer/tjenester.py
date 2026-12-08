"""Skrivingen i kontoer som ikke går gjennom Djangos egne skjemaer og views
(FR-17, NFR-2, AD-2, AD-8, AD-9, AD-10, AD-11, AD-19).

- `slett_konto`: sletter alle øktene til brukeren, også fra andre
  nettlesere, og raden i `Bruker` i én transaksjon, og logger ut etterpå.
  Feiler slettingen, rulles alt tilbake, og brukeren er fortsatt innlogget.
  `CASCADE` tar `CV` → `Analyse` → `Brev`/`CVForbedring` (AD-8). Det finnes
  ingen `pre_delete`- eller `post_delete`-mottakere på CV eller Analyse, så
  Django henter bare nøklene og leser aldri de krypterte feltene. Slettingen
  virker derfor også når CV-en ikke kan dekrypteres (AD-9).
  `PRAGMA secure_delete = ON` (`kjerne/database.py`) overskriver de slettede
  radene i selve databasefila (AD-19). Det gjelder ikke kopier, som
  tilbakerullingsjournalen eller sikkerhetskopier.

Kontoer importerer ingen andre apper enn kjerne (AD-2).
"""

from django.contrib.auth import logout
from django.contrib.sessions.models import Session
from django.db import transaction
from django.http import HttpRequest


def slett_konto(request: HttpRequest) -> None:
    """Sletter kontoen til den som er logget inn, og bare den (AD-10).

    Øktene har ingen fremmednøkkel til brukeren, så alle øktene leses og
    dekodes. Det er godtatt fordi tabellen er liten.

    Etterpå har `request` en ny, tom økt. Meldingen om slettet konto legges
    inn etter kallet, fordi `FallbackStorage` bruker økten når kaka blir for
    stor, og utloggingen tømmer økten (AD-20).
    """
    bruker = request.user
    pk = str(bruker.pk)
    with transaction.atomic():
        nokler = [
            okt.session_key
            for okt in Session.objects.iterator()
            if okt.get_decoded().get("_auth_user_id") == pk
        ]
        Session.objects.filter(session_key__in=nokler).delete()
        bruker.delete()
    logout(request)

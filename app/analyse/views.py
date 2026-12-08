"""Sidene i analyse (FR-6, FR-7, FR-14, NFR-4, AD-2, AD-8, AD-10, AD-15, AD-22).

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

Views kaller bare tjenestene i `analyse/tjenester.py` (AD-2).
"""

from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from analyse import tjenester
from kjerne import meldinger
from kjerne.grenser import BREV_MAKS
from kjerne.valg import Svarform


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
        {
            "brevtekst": tjenester.brevtekst(funnet),
            "kun_forslag": funnet.svarform == Svarform.KUN_FORSLAG,
            "sprak": funnet.analyse.sprak,
            "brev_maks": BREV_MAKS,
            "kopier": {
                "knapp": meldinger.KOPIER_KNAPP,
                "ok": meldinger.KOPIERT,
                "markert": meldinger.KOPIER_MARKERT,
            },
            "nytt_brev": nytt_brev,
            "aktivt_steg": 4,
            "siste_steg": 4,
        },
    )

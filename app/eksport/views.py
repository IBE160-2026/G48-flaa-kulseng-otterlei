"""Sidene i eksport (FR-23, NFR-4, AD-2, AD-10, AD-13, AD-15, AD-20, AD-22, story 7.2 og 7.3).

- `brev`: tar imot tekstfeltet i steg 4 med `POST` til `/resultat/brev/eksport/`
  og svarer med brevet som fil. Uten innlogging sendes brukeren til Logg
  inn med `next` til steg 4, ikke til denne adressen, som bare tar `POST`.
  `GET` for den som er innlogget, gir 405. Brevet hentes med `request.user`,
  og adressen har ingen ID (AD-10). Uten `Brev` sendes brukeren til det
  siste steget som kan nås (AD-22). Knappen som ble trykket (`format`),
  bestemmer om filen blir PDF (`eksport.pdf`, med `lang` fra
  `Analyse.sprak`, story 7.3) eller Markdown (`eksport.markdown`, story
  7.2). `Brev.svarform` bestemmer om teksten deles i avsnitt eller punkter,
  og filnavnet. Oppdelingen, skjemaet og feilene er de samme for begge
  formatene. Er teksten tom eller for lang, eller formatet ukjent, vises
  steg 4 på nytt med status 200, feiloppsummeringen og teksten brukeren
  skrev (AD-20).

Den redigerte teksten lagres aldri: ikke i `Brev`, i økten, i Django-meldinger
eller i logger. Eksporten sender ingenting til KI-tjenesten (NFR-4).
`eksport` avhenger av `analyse`, aldri omvendt (AD-2).
"""

from django.contrib.auth.views import redirect_to_login
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from analyse import tjenester
from eksport import markdown, pdf
from eksport.skjemaer import EksportSkjema
from eksport.tekst import del_opp, normaliser_linjeskift
from kjerne import meldinger


@never_cache
@require_POST
def brev(request: HttpRequest) -> HttpResponse:
    if not request.user.is_authenticated:
        # Ikke login_required: den gir next til denne adressen, som etter
        # innloggingen åpnes med GET og gir 405. Steg 4 er riktig mål.
        return redirect_to_login(reverse("analyse:brev"))
    funnet = tjenester.hent_brev(request.user)
    if funnet is None:
        return redirect(tjenester.sti_til_siste_steg(request.user))

    skjema = EksportSkjema(request.POST)
    if skjema.is_valid():
        deler = del_opp(skjema.cleaned_data["brevtekst"], funnet.svarform)
        if deler:
            if skjema.cleaned_data["format"] == "pdf":
                innhold = pdf.lag_pdf(deler, funnet.svarform, funnet.analyse.sprak)
                content_type = "application/pdf"
                filnavn = pdf.FILNAVN[funnet.svarform]
            else:
                innhold = markdown.lag_markdown(deler, funnet.svarform).encode("utf-8")
                content_type = "text/markdown; charset=utf-8"
                filnavn = markdown.FILNAVN[funnet.svarform]
            respons = HttpResponse(innhold, content_type=content_type)
            respons["Content-Disposition"] = f'attachment; filename="{filnavn}"'
            return respons
        # Teksten hadde bare punkttegn, for eksempel «–». Ingen tom fil.
        skjema.add_error("brevtekst", meldinger.BREV_TOMT)

    # Teksten brukeren skrev, står i feltet igjen. Er den bare mellomrom, blir feltet tomt.
    tekst = normaliser_linjeskift(request.POST.get("brevtekst", ""))
    return render(
        request,
        "analyse/brev.html",
        tjenester.steg4_kontekst(funnet, tekst=tekst if tekst.strip() else "", skjema=skjema),
    )

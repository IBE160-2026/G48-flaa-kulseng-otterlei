"""Skjemaet for å laste opp CV-en (FR-1, UX-DR8, UX-DR29, AD-13, AD-20).

`CVOpplastingSkjema` sjekker bare at det finnes en fil (AD-13). Type og
størrelse sjekkes av `dokumenter.pdf_innlesing.les_cv`, gjennom
`dokumenter.tjenester.lagre_cv`. `accept` gjør at filvelgeren viser PDF og
TXT, men er bare en hjelp: fila sjekkes uansett på tjeneren.

Django setter `aria-describedby` til hjelpeteksten og `aria-invalid` når
feltet har feil (UX-DR29). Alle feiltekster kommer fra `kjerne/meldinger.py`
(AD-20).
"""

from django import forms

from kjerne import meldinger


class CVOpplastingSkjema(forms.Form):
    fil = forms.FileField(
        label="CV-fil",
        help_text="PDF eller TXT, maks 5 MB.",
        error_messages={
            "required": meldinger.CV_FIL_MANGLER,
            "missing": meldinger.CV_FIL_MANGLER,
            "invalid": meldinger.CV_FIL_MANGLER,
            "empty": meldinger.CV_TEKST_TOM,
        },
        widget=forms.FileInput(
            attrs={"accept": ".pdf,.txt,application/pdf,text/plain", "class": "felt"}
        ),
    )

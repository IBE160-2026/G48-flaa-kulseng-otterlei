"""Skjemaet for eksporten i steg 4 (FR-23, AD-15, AD-20, story 7.2 og 7.3).

`EksportSkjema` tar imot tekstfeltet (`brevtekst`) og knappen som ble trykket
(`format`). Teksten får `\\r\\n` og `\\r` gjort om til `\\n` før mellomrom først
og sist fjernes og før lengden sjekkes mot `BREV_MAKS`, så en tekst som er
innenfor `maxlength` i nettleseren, også godtas her (utsatt fra story 5.5).
Tom tekst gir `BREV_TOMT`, og for lang tekst `BREV_FOR_LANGT`. Begge står i
`kjerne/meldinger.py` (AD-20).

`format` har valgene `pdf` (story 7.3) og `markdown` (story 7.2). Ukjent
eller manglende format gir `FORMAT_UKJENT`, så den innsendte verdien aldri
vises.

Skjemaet lages med `auto_id="%s"`, så id-en til feltet er `brevtekst`, som
tekstfeltet i steg 4, og lenken i feiloppsummeringen går til feltet.
"""

from django import forms

from eksport.tekst import normaliser_linjeskift
from kjerne import meldinger
from kjerne.grenser import BREV_MAKS


class Brevtekstfelt(forms.CharField):
    """Tekstfelt der linjeskiftene normaliseres før `strip` og lengdesjekken."""

    def to_python(self, value):
        if isinstance(value, str):
            value = normaliser_linjeskift(value)
        return super().to_python(value)


class EksportSkjema(forms.Form):
    brevtekst = Brevtekstfelt(
        error_messages={"required": meldinger.BREV_TOMT},
    )
    format = forms.ChoiceField(
        choices=[("pdf", "PDF"), ("markdown", "Markdown")],
        error_messages={
            "required": meldinger.FORMAT_UKJENT,
            "invalid_choice": meldinger.FORMAT_UKJENT,
        },
    )

    def __init__(self, *args, **kwargs) -> None:
        kwargs.setdefault("auto_id", "%s")
        super().__init__(*args, **kwargs)

    def clean_brevtekst(self) -> str:
        tekst = self.cleaned_data["brevtekst"]
        if len(tekst) > BREV_MAKS:
            raise forms.ValidationError(meldinger.BREV_FOR_LANGT, code="max_length")
        return tekst

"""Skjemaet i steg 2 (FR-3, FR-4, AD-7, AD-15, AD-16, AD-20, UX-DR13, UX-DR29, UX-DR33).

`AnnonseSkjema` har tre felt:

- `annonse`: stillingsannonsen. Linjeskiftene gjøres om til `\\n`, og
  mellomrom først og sist fjernes før lengden sjekkes mot `ANNONSE_MIN` og
  `ANNONSE_MAKS` (AD-15). Nettleseren sender linjeskift som `\\r\\n`, men
  teller dem som ett tegn i `maxlength` og i tegntelleren. Tom annonse gir
  samme melding som en for kort (UX-DR33).
- `sprak`: radioknapper med valgene i `kjerne.valg.Sprak`, norsk
  forhåndsvalgt (AD-16).
- `onskede_nokkelord`: valgfritt. Deles opp på komma og linjeskift, tomme
  fjernes, og duplikater fjernes uansett store og små bokstaver. Første
  skrivemåte beholdes. Flere enn `ONSKEDE_NOKKELORD_MAKS` gir en melding ved
  feltet (AD-7, AD-15). `cleaned_data` har en liste.

Django setter `required` og `minlength` på annonsefeltet ut fra grensene.
`maxlength` fjernes, fordi nettleseren ellers kutter en for lang annonse uten
å si fra. Django setter også og `aria-invalid` og `aria-describedby` når feltet har feil
(UX-DR29). Alle feiltekster kommer fra `kjerne/meldinger.py` (AD-20).
Et gyldig skjema lagres med `analyse.tjenester.kjor_analyse` (story 3.3).
"""

import re

from django import forms

from kjerne import meldinger
from kjerne.grenser import ANNONSE_MAKS, ANNONSE_MIN, ONSKEDE_NOKKELORD_MAKS
from kjerne.valg import Sprak

_SKILLE = re.compile(r"[,;\r\n]+")


class TekstMedLinjeskiftFelt(forms.CharField):
    """`CharField` som gjør `\\r\\n` og `\\r` om til `\\n` før lengden sjekkes."""

    def to_python(self, value):
        tekst = super().to_python(value)
        return tekst.replace("\r\n", "\n").replace("\r", "\n")


def del_opp_nokkelord(tekst: str) -> list[str]:
    """Nøkkelordene i teksten, delt på komma, semikolon og linjeskift.

    Uten tomme, uten de som bare er tegn som «-», og uten duplikater (casefold).
    """
    sett: set[str] = set()
    nokkelord = []
    for ord_ in _SKILLE.split(tekst):
        ord_ = " ".join(ord_.split())
        # Et nøkkelord må ha minst én bokstav eller ett tall, så «-» telles ikke.
        if any(tegn.isalnum() for tegn in ord_) and ord_.casefold() not in sett:
            sett.add(ord_.casefold())
            nokkelord.append(ord_)
    return nokkelord


class AnnonseSkjema(forms.Form):
    annonse = TekstMedLinjeskiftFelt(
        label="Stillingsannonse",
        help_text=f"Mellom {ANNONSE_MIN} og {ANNONSE_MAKS:,} tegn.".replace(",", "\u00a0"),
        min_length=ANNONSE_MIN,
        max_length=ANNONSE_MAKS,
        error_messages={
            "required": meldinger.ANNONSE_FOR_KORT,
            "min_length": meldinger.ANNONSE_FOR_KORT,
            "max_length": meldinger.ANNONSE_FOR_LANG,
            "null_characters_not_allowed": meldinger.UGYLDIG_TEGN,
        },
        widget=forms.Textarea(attrs={"rows": 14, "class": "felt", "data-tegnteller": ""}),
    )
    sprak = forms.ChoiceField(
        label="Språk i svaret fra KI",
        choices=Sprak.choices,
        initial=Sprak.NORSK,
        error_messages={
            "required": meldinger.SPRAK_UGYLDIG,
            "invalid_choice": meldinger.SPRAK_UGYLDIG,
        },
        widget=forms.RadioSelect,
    )
    onskede_nokkelord = forms.CharField(
        label="Ønskede nøkkelord (valgfritt)",
        help_text=f"Skill med komma. Maks {ONSKEDE_NOKKELORD_MAKS}.",
        required=False,
        error_messages={"null_characters_not_allowed": meldinger.UGYLDIG_TEGN},
        widget=forms.TextInput(attrs={"class": "felt", "placeholder": "f.eks. Django, smidig"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Uten maxlength i HTML-en: nettleseren ville kuttet en lang annonse uten
        # å si fra, også med novalidate. Tjeneren gir meldingen i stedet
        # (gjennomgangen av PR #144).
        self.fields["annonse"].widget.attrs.pop("maxlength", None)

    def clean_onskede_nokkelord(self) -> list[str]:
        nokkelord = del_opp_nokkelord(self.cleaned_data["onskede_nokkelord"])
        if len(nokkelord) > ONSKEDE_NOKKELORD_MAKS:
            raise forms.ValidationError(meldinger.FOR_MANGE_NOKKELORD)
        return nokkelord

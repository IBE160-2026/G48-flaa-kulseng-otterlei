"""Skjemaene for registrering og innlogging (FR-12, FR-13, NFR-3, AD-2, AD-10, AD-11, AD-15, AD-20).

`RegistreringSkjema` har feltene E-post, Passord og avkrysningen for
personvern. E-posten normaliseres med `BrukerManager.normalize_email` før
duplikatsjekken, så samme adresse med andre store og små bokstaver eller
mellomrom først og sist gir «Denne e-posten er allerede registrert.» (AD-11,
issue #60). Den eneste passordregelen er minst `PASSORD_MIN` tegn, talt uten
mellomrom først og sist som de andre grensene (FR-12, AD-15). Passordet
lagres slik det ble skrevet, bare som hash med `set_password` (NFR-3).

`InnloggingSkjema` er Djangos `AuthenticationForm` med E-post og Passord.
Feil e-post og feil passord gir samme melding, `INNLOGGING_FEILET`, som en
feil uten felt, så den står i feiloppsummeringen (FR-13, AD-20). E-posten
normaliseres av `BrukerManager.get_by_natural_key` når Django slår opp
brukeren, så store bokstaver og mellomrom først og sist logger inn (AD-11,
issue #60).

Alle feiltekster kommer fra `kjerne/meldinger.py` (AD-20), og grensen fra
`kjerne/grenser.py` (AD-15). Skjemaet importerer ingen andre apper enn
kjerne (AD-2).
"""

from django import forms
from django.contrib.auth.forms import AuthenticationForm

from kjerne import meldinger
from kjerne.grenser import PASSORD_MIN
from kontoer.models import Bruker, BrukerManager


class RegistreringSkjema(forms.ModelForm):
    # strip=True (standard) fjerner mellomrom først og sist før valideringen,
    # og clean_email gjør resten. Bruker.full_clean() kalles aldri på rå
    # e-post, fordi den avviser mellomrom før clean() normaliserer (#60).
    email = forms.EmailField(
        label="E-post",
        max_length=254,
        # «unique» gjelder bare hvis en annen forespørsel lager samme e-post
        # mellom clean_email og modellens sjekk av unike felt.
        error_messages={"unique": meldinger.BRUKER_FINNES},
        widget=forms.EmailInput(attrs={"autocomplete": "email", "class": "felt"}),
    )
    passord = forms.CharField(
        label="Passord",
        # Passordet skal brukes slik det er skrevet, også mellomrom.
        strip=False,
        help_text=f"Minst {PASSORD_MIN} tegn.",
        # render_value=False: passordet fylles aldri inn igjen i skjemaet.
        widget=forms.PasswordInput(
            render_value=False, attrs={"autocomplete": "new-password", "class": "felt"}
        ),
    )
    personvern = forms.BooleanField(
        label="Jeg har lest hvordan appen behandler CV-en min",
        help_text="Les hvordan appen behandler CV-en din",
        error_messages={"required": meldinger.PERSONVERN_MANGLER},
    )

    class Meta:
        model = Bruker
        fields = ["email"]

    def clean_email(self) -> str:
        email = BrukerManager.normalize_email(self.cleaned_data["email"])
        if Bruker.objects.filter(email=email).exists():
            raise forms.ValidationError(meldinger.BRUKER_FINNES, code="unique")
        return email

    def clean_passord(self) -> str:
        passord = self.cleaned_data["passord"]
        # Lengden telles uten mellomrom først og sist (kjerne/grenser.py), men
        # passordet lagres slik det ble skrevet (strip=False). PASSORD_MIN er
        # den eneste regelen (FR-12), så AUTH_PASSWORD_VALIDATORS brukes ikke
        # her, og ingen melding kommer utenfor kjerne/meldinger.py (AD-20).
        if len(passord.strip()) < PASSORD_MIN:
            raise forms.ValidationError(meldinger.PASSORD_FOR_KORT, code="password_too_short")
        return passord

    def save(self, commit: bool = True) -> Bruker:
        bruker = super().save(commit=False)
        bruker.set_password(self.cleaned_data["passord"])
        if commit:
            bruker.save()
        return bruker


class InnloggingSkjema(AuthenticationForm):
    # Feltet heter username, fordi AuthenticationForm sender det videre til
    # authenticate(). EmailField fjerner mellomrom først og sist.
    username = forms.EmailField(
        label="E-post",
        widget=forms.EmailInput(attrs={"autocomplete": "email", "class": "felt"}),
    )
    password = forms.CharField(
        label="Passord",
        # Passordet skal brukes slik det er skrevet, også mellomrom.
        strip=False,
        # render_value=False: passordet fylles aldri inn igjen i skjemaet.
        widget=forms.PasswordInput(
            render_value=False, attrs={"autocomplete": "current-password", "class": "felt"}
        ),
    )

    # Samme melding for ukjent e-post, feil passord og deaktivert konto (FR-13).
    error_messages = {
        "invalid_login": meldinger.INNLOGGING_FEILET,
        "inactive": meldinger.INNLOGGING_FEILET,
    }

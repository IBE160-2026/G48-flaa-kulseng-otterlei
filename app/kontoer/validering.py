"""Passordregelen for hele appen (FR-12, AD-15).

`MinimumLengdeUtenMellomrom` brukes i `AUTH_PASSWORD_VALIDATORS`, så
`createsuperuser` og `changepassword` følger samme regel som registreringen:
minst `PASSORD_MIN` tegn, talt uten mellomrom først og sist. Passordet lagres
likevel slik det ble skrevet.
"""

from django.contrib.auth.password_validation import MinimumLengthValidator
from django.core.exceptions import ValidationError

from kjerne import meldinger


class MinimumLengdeUtenMellomrom(MinimumLengthValidator):
    def validate(self, password, user=None):
        if len(password.strip()) < self.min_length:
            raise ValidationError(meldinger.PASSORD_FOR_KORT, code="password_too_short")

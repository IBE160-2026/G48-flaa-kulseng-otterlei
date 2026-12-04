"""Krypterte felttyper for alt dokumentinnhold (FR-15, NFR-3, AD-9).

Dokumentinnhold lagres bare i disse feltene, aldri i vanlige `TextField`,
`JSONField` eller `BinaryField`. Verdien krypteres med `kjerne.kryptering`
før den skrives, og lagres som et Fernet-token i en tekstkolonne. `None`
lagres som NULL og krypteres ikke. Kan en verdi ikke dekrypteres, kaster
feltet `kjerne.feil.Dekrypteringsfeil`.

Søk og filtrering på innholdet virker ikke, fordi samme verdi gir et nytt
token hver gang.
"""

import json
from typing import Any

from django import forms
from django.db import models

from kjerne.kryptering import dekrypter, krypter


class _KryptertFelt(models.Field):
    """Felles logikk: verdi → bytes → Fernet-token, og tilbake."""

    def get_internal_type(self) -> str:
        return "TextField"

    def _til_bytes(self, verdi: Any) -> bytes:
        raise NotImplementedError

    def _fra_bytes(self, data: bytes) -> Any:
        raise NotImplementedError

    def get_prep_value(self, value: Any) -> str | None:
        value = super().get_prep_value(value)
        if value is None:
            return None
        return krypter(self._til_bytes(value))

    def from_db_value(self, value: str | None, expression, connection) -> Any:
        if value is None:
            return None
        return self._fra_bytes(dekrypter(value))


class KryptertTekstFelt(_KryptertFelt):
    """Tekst, for eksempel CV-teksten, annonsen og filnavnet."""

    def _til_bytes(self, verdi: Any) -> bytes:
        if not isinstance(verdi, str):
            raise TypeError(f"KryptertTekstFelt tar bare imot str, ikke {type(verdi).__name__}.")
        return verdi.encode("utf-8")

    def _fra_bytes(self, data: bytes) -> str:
        return data.decode("utf-8")

    def formfield(self, **kwargs):
        # Som TextField: et tekstområde i skjemaer
        return super().formfield(**{"widget": forms.Textarea, **kwargs})


class KryptertJSONFelt(_KryptertFelt):
    """JSON, for eksempel KI-svar fra `model_dump(mode="json")` (AD-9).

    Tar bare imot verdier som blir like etter en tur gjennom JSON. Tupler,
    tall som nøkler, NaN og objekter som ikke er JSON gir `ValueError` eller
    `TypeError`, så verdien som leses tilbake alltid er den samme som ble lagret.
    """

    def _til_bytes(self, verdi: Any) -> bytes:
        tekst = json.dumps(verdi, ensure_ascii=False, allow_nan=False)
        if json.loads(tekst) != verdi:
            raise ValueError("KryptertJSONFelt tar bare imot gyldige JSON-verdier.")
        return tekst.encode("utf-8")

    def _fra_bytes(self, data: bytes) -> Any:
        return json.loads(data.decode("utf-8"))


class KryptertBinaerFelt(_KryptertFelt):
    """Bytes, for eksempel den opplastede CV-filen."""

    def __init__(self, *args, **kwargs) -> None:
        kwargs.setdefault("editable", False)
        super().__init__(*args, **kwargs)

    def deconstruct(self):
        navn, sti, args, kwargs = super().deconstruct()
        if kwargs.get("editable") is False:
            del kwargs["editable"]
        else:
            kwargs["editable"] = True
        return navn, sti, args, kwargs

    def _til_bytes(self, verdi: Any) -> bytes:
        if not isinstance(verdi, (bytes, bytearray, memoryview)):
            raise TypeError(f"KryptertBinaerFelt tar bare imot bytes, ikke {type(verdi).__name__}.")
        return bytes(verdi)

    def _fra_bytes(self, data: bytes) -> bytes:
        return data

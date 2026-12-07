"""KI-klienten i testmodus: lagrede svar for eksempelparene (FR-9 – FR-11, AD-3, AD-6).

`TestmodusKlient` kaller aldri Claude. Den finner eksempelparet CV-en og
annonsen hører til med `ki.eksempelpar.finn_par()`, leser fila fra
`svarfil()` og gir `svar` validert mot returtypen i `ki/modeller.py`.

- Ingen treff, eller ingen fil for innstillingene: `IkkeITestmodus` (FR-11).
- En fil som ikke kan leses som returtypen: `KIUgyldigSvar`.
- Et brev med en annen `svarform` enn innstillingene: `KIUgyldigSvar`. De
  lagrede brevene er `model_dump` av `Brev` og har `svarform` (AD-6).

Svarene avhenger bare av paret, operasjonen og innstillingene i filnavnet.
`mangler`, `onskede_nokkelord` og `resultat` brukes ikke i testmodus, fordi
det bare finnes ett lagret svar per kombinasjon (AD-6).
"""

import json

from pydantic import BaseModel

from ki import eksempelpar
from ki.modeller import (
    Brev,
    CVForbedringer,
    Forklaring,
    GapAnalyse,
    Innstillinger,
    SprakKode,
)
from ki.port import IkkeITestmodus, KIUgyldigSvar
from nokkelord.modeller import Nokkelordresultat


class TestmodusKlient:
    """`KIKlient` som gir de lagrede svarene for eksempelparene (AD-3, AD-6)."""

    # Navnet starter med «Test», så pytest må ikke prøve å samle klassen som tester.
    __test__ = False

    def gap_analyse(self, cv_tekst: str, annonse: str, sprak: SprakKode) -> GapAnalyse:
        return self._svar(GapAnalyse, cv_tekst, annonse, "gap_analyse", sprak=sprak)

    def brev(
        self, cv_tekst: str, annonse: str, innstillinger: Innstillinger, mangler: list[str]
    ) -> Brev:
        brev = self._svar(
            Brev,
            cv_tekst,
            annonse,
            "brev",
            sprak=innstillinger.sprak,
            tone=innstillinger.tone,
            svarform=innstillinger.svarform,
        )
        if brev.svarform != innstillinger.svarform:
            raise KIUgyldigSvar(
                f"Det lagrede brevet har svarformen {brev.svarform}, men "
                f"{innstillinger.svarform} ble valgt."
            )
        return brev

    def cv_forbedring(
        self, cv_tekst: str, annonse: str, sprak: SprakKode, mangler: list[str]
    ) -> CVForbedringer:
        return self._svar(CVForbedringer, cv_tekst, annonse, "cv_forbedring", sprak=sprak)

    def nokkelord_forklaring(
        self, cv_tekst: str, annonse: str, sprak: SprakKode, resultat: Nokkelordresultat
    ) -> Forklaring:
        return self._svar(Forklaring, cv_tekst, annonse, "nokkelord_forklaring", sprak=sprak)

    def _svar[T: BaseModel](
        self, returtype: type[T], cv_tekst: str, annonse: str, operasjon: str, **innstillinger: str
    ) -> T:
        par = eksempelpar.finn_par(cv_tekst, annonse)
        if par is None:
            raise IkkeITestmodus("CV-en og annonsen er ikke et eksempelpar.")

        fil = eksempelpar.svarfil(par, operasjon, **innstillinger)
        try:
            innhold = fil.read_text(encoding="utf-8")
        except FileNotFoundError:
            raise IkkeITestmodus(f"Det finnes ikke noe lagret svar i {fil.name} for par {par}.") from None

        try:
            return returtype.model_validate(json.loads(innhold)["svar"])
        except (ValueError, KeyError, TypeError):
            # ValidationError og JSONDecodeError er underklasser av ValueError.
            raise KIUgyldigSvar(
                f"Det lagrede svaret i {fil.name} for par {par} kan ikke leses som "
                f"{returtype.__name__}."
            ) from None

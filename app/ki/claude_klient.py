"""KI-klienten i KI-modus: Claude API med strukturerte svar (FR-5, NFR-4, NFR-5, NFR-9, AD-4, AD-5, AD-10).

`ClaudeKlient` bruker den offisielle `anthropic`-pakken. Svaret hentes med
`messages.parse` og valideres mot returtypen i `ki/modeller.py`. Promptene
leses fra `ki/prompter/` med `ki.prompt.bygg()`.

Innstillingene følger AD-4:
- modellen fra `settings.KI_MODELL`
- `timeout=60` og `max_retries=0`, så ett kall aldri varer over 60 sekunder.
  Brukeren prøver igjen selv.
- `effort` og `max_tokens` er satt eksplisitt. `max_tokens=16000` er en
  startverdi som justeres etter evalueringsrapporten (story 4.5).
- `temperature`, `top_p` og `top_k` sendes ikke, fordi API-et avviser dem.
- Ingen automatisk bytte til en annen modell når Claude avviser et svar.

Svar og feil oversettes til `KIFeil` (AD-3, AD-4):

| Fra API-et | Blir |
|---|---|
| `stop_reason` er `refusal` eller `max_tokens`, eller svaret validerer ikke | `KIUgyldigSvar` |
| tidsavbrudd | `KITidsavbrudd` |
| HTTP 401 | `KIUgyldigNokkel` |
| forbruksgrensen i Claude Console | `KIForbruksgrense` |
| alt annet | `KIUtilgjengelig` |

Unntakene har faste tekster og kastes med `from None`. API-nøkkelen,
CV-teksten og annonsen havner derfor aldri i unntakstekster, og klienten
logger ingenting (AD-10).

Til Claude sendes bare CV-teksten, annonsen og de innstillingene og listene
operasjonen tar imot (for eksempel `mangler` fra `ki.mangler.samle_mangler()`).
Ønskede nøkkelord (`Innstillinger.onskede_nokkelord`) og noe fra kontoen
sendes aldri (NFR-4).

CV-forslagene (story 6.1) hentes rett som `CVForbedringer`. Prompten sier at
`del_av_cv` er et ordrett utdrag, og at krav i `mangler` bare kan stå som
spørsmål. Om utdraget faktisk står i CV-en, måles i evalueringsrapporten
(`ki.evaluering.cv_del`), ikke her.

Forklaringen av nøkkelordanalysen (story 4.6) hentes som `Forklaring`. KI får
resultatet appen har telt (`Nokkelordresultat`): andelen som prosent og
listene med nøkkelord som finnes og mangler. Prompten sier at resultatet er
riktig og ikke skal telles på nytt (AD-7). Om forklaringen påstår at søkeren
har et nøkkelord som mangler, måles i evalueringsrapporten
(`ki.evaluering.forklaring_del`), ikke her.

Brevet hentes som `BrevTekst`, uten `svarform`, så modellen ikke kan velge
en annen svarform. Koden lager `Brev` med svarformen fra `Innstillinger`, og
passer feltene ikke med den, kastes `KIUgyldigSvar` (AD-8).

`siste_bruk` er tokenbruken i det siste kallet som fikk et svar fra API-et.
Feiler `messages.parse` selv, finnes ikke svaret, og `siste_bruk` er `None`. Evaluerings-
rapporten fra `lag_lagrede_svar` regner kostnaden ut fra den (NFR-9, story 4.5).
"""

from dataclasses import dataclass

import anthropic
import pydantic
from django.conf import settings

from ki.modeller import (
    Brev,
    BrevTekst,
    CVForbedringer,
    Forklaring,
    GapAnalyse,
    Innstillinger,
    SprakKode,
)
from ki.port import (
    KIForbruksgrense,
    KITidsavbrudd,
    KIUgyldigNokkel,
    KIUgyldigSvar,
    KIUtilgjengelig,
)
from ki.prompt import SPRAK_NAVN, SVARFORM_NAVN, TONE_NAVN, Prompt, bygg, punktliste
from nokkelord.modeller import Nokkelordresultat

TIDSAVBRUDD_SEKUNDER = 60
EFFORT = "low"
MAKS_TOKENS = 16000

# Forbruksgrensen gjenkjennes på feilkoden, eller på starten av feilmeldingen (AD-4).
FORBRUKSGRENSE_KODE = "enforced_spend_limit_reached"
FORBRUKSGRENSE_MELDING = "You have reached your specified"

UGYLDIGE_STOPP = {"refusal", "max_tokens"}


@dataclass(frozen=True)
class Tokenbruk:
    """Tokens inn og ut i ett kall. Tenkingen er med i tokens ut (AD-4)."""

    inn: int
    ut: int


def lag_anthropic_klient() -> anthropic.Anthropic:
    """Klienten mot Claude API, med innstillingene i AD-4."""
    return anthropic.Anthropic(
        api_key=settings.ANTHROPIC_API_KEY,
        timeout=TIDSAVBRUDD_SEKUNDER,
        max_retries=0,
    )


def _feilmelding(feil: anthropic.APIStatusError) -> str:
    """`error.message` fra svaret, eller tom tekst."""
    body = feil.body
    if isinstance(body, dict) and isinstance(body.get("error"), dict):
        melding = body["error"].get("message")
        if isinstance(melding, str):
            return melding
    return ""


def er_forbruksgrense(feil: anthropic.APIStatusError) -> bool:
    """Sann når feilen er forbruksgrensen i Claude Console (AD-4, NFR-9)."""
    return feil.error_code == FORBRUKSGRENSE_KODE or _feilmelding(feil).startswith(
        FORBRUKSGRENSE_MELDING
    )


class ClaudeKlient:
    """`KIKlient` som spør Claude API (AD-3, AD-4)."""

    def __init__(self, klient: anthropic.Anthropic | None = None) -> None:
        # Testene sender inn en falsk klient, så ingen test bruker nettverket (AD-17).
        self._klient = klient if klient is not None else lag_anthropic_klient()
        self.siste_bruk: Tokenbruk | None = None

    def gap_analyse(self, cv_tekst: str, annonse: str, sprak: SprakKode) -> GapAnalyse:
        prompt = bygg("gap_analyse", cv_tekst=cv_tekst, annonse=annonse, sprak=SPRAK_NAVN[sprak])
        return self._spor(prompt, GapAnalyse)

    def brev(
        self, cv_tekst: str, annonse: str, innstillinger: Innstillinger, mangler: list[str]
    ) -> Brev:
        prompt = bygg(
            "brev",
            cv_tekst=cv_tekst,
            annonse=annonse,
            sprak=SPRAK_NAVN[innstillinger.sprak],
            tone=TONE_NAVN[innstillinger.tone],
            svarform=SVARFORM_NAVN[innstillinger.svarform],
            mangler=punktliste(mangler),
        )
        tekst = self._spor(prompt, BrevTekst)
        try:
            return Brev(svarform=innstillinger.svarform, **tekst.model_dump())
        except pydantic.ValidationError:
            raise KIUgyldigSvar("Brevet fra Claude passet ikke med svarformen.") from None

    def cv_forbedring(
        self, cv_tekst: str, annonse: str, sprak: SprakKode, mangler: list[str]
    ) -> CVForbedringer:
        prompt = bygg(
            "cv_forbedring",
            cv_tekst=cv_tekst,
            annonse=annonse,
            sprak=SPRAK_NAVN[sprak],
            mangler=punktliste(mangler),
        )
        return self._spor(prompt, CVForbedringer)

    def nokkelord_forklaring(
        self, cv_tekst: str, annonse: str, sprak: SprakKode, resultat: Nokkelordresultat
    ) -> Forklaring:
        prompt = bygg(
            "nokkelord_forklaring",
            cv_tekst=cv_tekst,
            annonse=annonse,
            sprak=SPRAK_NAVN[sprak],
            andel=f"{round(resultat.andel * 100)} %",
            funnet=punktliste(resultat.funnet),
            mangler_nokkelord=punktliste(resultat.mangler),
        )
        return self._spor(prompt, Forklaring)

    def _spor[T: pydantic.BaseModel](self, prompt: Prompt, returtype: type[T]) -> T:
        """Sender ett kall og gir svaret som returtypen, eller kaster en `KIFeil`."""
        self.siste_bruk = None
        try:
            svar = self._klient.messages.parse(
                model=settings.KI_MODELL,
                max_tokens=MAKS_TOKENS,
                system=prompt.system,
                messages=[{"role": "user", "content": prompt.melding}],
                output_format=returtype,
                output_config={"effort": EFFORT},
            )
        # APITimeoutError er en underklasse av APIConnectionError, og
        # AuthenticationError av APIStatusError, så rekkefølgen betyr noe.
        except anthropic.APITimeoutError:
            raise KITidsavbrudd("Claude API svarte ikke innen 60 sekunder.") from None
        except anthropic.AuthenticationError:
            raise KIUgyldigNokkel("Claude API avviste API-nøkkelen (HTTP 401).") from None
        except anthropic.APIStatusError as feil:
            if er_forbruksgrense(feil):
                raise KIForbruksgrense("Forbruksgrensen i Claude Console er nådd.") from None
            raise KIUtilgjengelig(f"Claude API svarte med HTTP {feil.status_code}.") from None
        except anthropic.APIError:
            raise KIUtilgjengelig("Fikk ikke kontakt med Claude API.") from None
        except pydantic.ValidationError:
            # parse() validerer svaret mens det leses, så et avkortet svar kan
            # feile her før stop_reason kan sjekkes.
            raise KIUgyldigSvar("Svaret fra Claude passet ikke med formatet.") from None

        # Tokens betales også når svaret avvises, så bruken settes før sjekkene av
        # stop_reason. Kastet parse() over, finnes ikke svaret, og bruken er ukjent.
        self.siste_bruk = Tokenbruk(inn=svar.usage.input_tokens, ut=svar.usage.output_tokens)
        if svar.stop_reason in UGYLDIGE_STOPP:
            raise KIUgyldigSvar(f"Claude stoppet med stop_reason={svar.stop_reason}.")
        if not isinstance(svar.parsed_output, returtype):
            raise KIUgyldigSvar("Svaret fra Claude manglet strukturert innhold.")
        return svar.parsed_output

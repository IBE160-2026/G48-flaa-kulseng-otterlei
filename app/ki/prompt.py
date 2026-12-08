"""Leser promptfilene i ki/prompter/ og fyller dem ut (NFR-3, NFR-4, AD-5).

Det er én fil per operasjon i `KIKlient` (AD-3). Teksten under `## System` er
systemprompten, og teksten under `## Melding` er brukermeldingen. Teksten over
`## System` er en forklaring til gruppa og sendes ikke. Formatet står i
`ki/prompter/README.md`.

`bygg()` er felles for alle fire operasjonene, og for `lag_lagrede_svar`
(story 4.5):

- `{{navn}}` byttes ut i én omgang med vanlig strengerstatning, ikke med
  `str.format`. Da gir krøllparenteser i en CV ingen feil, og en CV som
  inneholder `{{annonse}}`, blir ikke fylt ut med annonsen.
- `<cv>`, `</cv>`, `<annonse>` og `</annonse>` fjernes fra CV-teksten og
  annonsen, uansett store og små bokstaver, så en CV ikke kan lukke
  datablokken og legge inn egne instruksjoner (NFR-3).
"""

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

PROMPTMAPPE = Path(__file__).resolve().parent / "prompter"

# Verdiene {{sprak}}, {{tone}} og {{svarform}} får i promptene (ki/prompter/README.md).
SPRAK_NAVN = {"nb": "norsk bokmål", "en": "engelsk"}
TONE_NAVN = {"formell": "formell", "uformell": "uformell"}
SVARFORM_NAVN = {"fullt_utkast": "fullt utkast", "kun_forslag": "kun forslag"}

# Verdien en tom liste får i promptene, for eksempel {{mangler}}.
TOM_LISTE = "(ingen)"

_OVERSKRIFT_SYSTEM = re.compile(r"^## System[ \t]*$", flags=re.MULTILINE)
_OVERSKRIFT_MELDING = re.compile(r"^## Melding[ \t]*$", flags=re.MULTILINE)
_PLASSHOLDER = re.compile(r"\{\{(\w+)\}\}")
_DATAMERKE = re.compile(r"<\s*/?\s*(?:cv|annonse)\s*>", flags=re.IGNORECASE)


@dataclass(frozen=True)
class Prompt:
    """Systemprompten og brukermeldingen for ett kall."""

    system: str
    melding: str


def les_prompt(operasjon: str) -> Prompt:
    """Promptfila for operasjonen, delt i system og melding, uten utfylling (AD-5)."""
    tekst = (PROMPTMAPPE / f"{operasjon}.md").read_text(encoding="utf-8")
    system = _OVERSKRIFT_SYSTEM.search(tekst)
    melding = _OVERSKRIFT_MELDING.search(tekst)
    if system is None or melding is None or melding.start() < system.end():
        raise ValueError(f"{operasjon}.md må ha «## System» og deretter «## Melding».")
    return Prompt(
        system=tekst[system.end() : melding.start()].strip(),
        melding=tekst[melding.end() :].strip(),
    )


def prompt_hash(operasjon: str) -> str:
    """sha256 av hele promptfila, også forklaringen øverst (AD-6).

    `read_text` gjør `\\r\\n` om til `\\n`, så hashen blir den samme på Windows,
    der git kan sjekke ut fila med `\\r\\n`.
    """
    tekst = (PROMPTMAPPE / f"{operasjon}.md").read_text(encoding="utf-8")
    return hashlib.sha256(tekst.encode("utf-8")).hexdigest()


def fjern_datamerker(tekst: str) -> str:
    """Fjerner `<cv>`, `</cv>`, `<annonse>` og `</annonse>` fra brukerens tekst (NFR-3, AD-5).

    Erstatningen gjentas til teksten ikke endres, så et merke inne i et annet
    (`</c</cv>v>`) ikke blir et nytt merke.
    """
    while (renset := _DATAMERKE.sub("", tekst)) != tekst:
        tekst = renset
    return tekst


def fyll_inn(mal: str, verdier: dict[str, str]) -> str:
    """Bytter ut hver `{{navn}}` i malen med verdien, i én omgang.

    Mangler en verdi for en plassholder i malen, kastes `ValueError`, så en
    endret promptfil ikke sender `{{navn}}` til Claude.
    """
    mangler = sorted(set(_PLASSHOLDER.findall(mal)) - set(verdier))
    if mangler:
        raise ValueError(f"Mangler verdier for plassholderne {mangler}.")
    return _PLASSHOLDER.sub(lambda treff: verdier[treff.group(1)], mal)


def punktliste(elementer: list[str]) -> str:
    """Elementene som linjer med «- » foran, eller `(ingen)` for en tom liste.

    Brukes for `{{mangler}}` og de andre listene i promptene
    (ki/prompter/README.md). Datamerkene fjernes, fordi kravene kommer fra
    annonsen via gap-analysen (NFR-3).
    """
    if not elementer:
        return TOM_LISTE
    return "\n".join(f"- {fjern_datamerker(element)}" for element in elementer)


def bygg(operasjon: str, *, cv_tekst: str, annonse: str, **verdier: str) -> Prompt:
    """Promptfila for operasjonen, fylt ut, med datamerkene fjernet fra CV-en og annonsen."""
    prompt = les_prompt(operasjon)
    alle = {
        **verdier,
        "cv_tekst": fjern_datamerker(cv_tekst),
        "annonse": fjern_datamerker(annonse),
    }
    return Prompt(system=fyll_inn(prompt.system, alle), melding=fyll_inn(prompt.melding, alle))

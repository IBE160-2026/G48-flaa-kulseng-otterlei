"""Brevet som Markdown (FR-23, story 7.2).

`lag_markdown(deler, svarform)` tar delene fra `eksport.tekst.del_opp`. Fullt
utkast blir avsnitt skilt med én tom linje, og kun forslag blir en
punktliste med `- ` foran hvert punkt. Et linjeskift inne i et avsnitt (for
eksempel «Hilsen» og navnet) blir et hardt linjeskift med to mellomrom på
slutten av linjen, så det ikke slås sammen til én linje når filen vises.
Teksten escapes ikke, fordi filen skal ha hele teksten slik brukeren skrev
den. Filen slutter med ett linjeskift.

`FILNAVN` gir filnavnet etter `Brev.svarform`, aldri navn, e-post eller ID.
"""

from kjerne.valg import Svarform

FILNAVN = {
    Svarform.FULLT_UTKAST: "soknadsbrev.md",
    Svarform.KUN_FORSLAG: "brevforslag.md",
}


def lag_markdown(deler: list[str], svarform: str) -> str:
    """Avsnittene skilt med tom linje, eller punktene som `- punkt`."""
    if svarform == Svarform.KUN_FORSLAG:
        return "".join(f"- {punkt}\n" for punkt in deler)
    return "\n\n".join(avsnitt.replace("\n", "  \n") for avsnitt in deler) + "\n"

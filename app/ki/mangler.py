"""Kravene og nøkkelordene som mangler i CV-en (FR-8, AD-5).

`samle_mangler()` er det eneste stedet `mangler` lages. Listen sendes til
`brev` og `cv_forbedring` i `KIKlient`, så promptene kan passe på at det som
mangler, aldri påstås som noe søkeren kan. Funksjonen skal brukes av
`lag_lagrede_svar` (story 5.2), `analyse` (story 5.4) og `cv_forbedring`
(story 6.1). Den ligger i `ki/`, fordi `ki` ikke får importere `analyse` (AD-2).
"""

from ki.modeller import GapAnalyse
from nokkelord.modeller import Nokkelordresultat


def samle_mangler(gap: GapAnalyse, resultat: Nokkelordresultat) -> list[str]:
    """Kravene med status `mangler` i gap-analysen og nøkkelordene i `resultat.mangler`.

    Mellomrom før og etter fjernes, og tomme elementer hoppes over.
    Duplikater fjernes uansett store og små bokstaver. Den første skrivemåten
    beholdes, og gap-analysen kommer før nøkkelordene. Listen sorteres med
    `key=str.casefold`.
    """
    unike: dict[str, str] = {}
    kandidater = [krav.krav for krav in gap.krav if krav.status == "mangler"] + resultat.mangler
    for tekst in kandidater:
        if tekst := tekst.strip():
            unike.setdefault(tekst.casefold(), tekst)
    return sorted(unike.values(), key=str.casefold)

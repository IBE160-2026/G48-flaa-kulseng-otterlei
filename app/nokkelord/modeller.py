"""Typene i nøkkelordanalysen (FR-19, FR-20, AD-3, AD-7).

`Nokkelord` har samme form som en oppføring i `nokkelord/ordliste.json`.
`Nokkelordresultat` er det `match` gir, og det `ki.port.KIKlient.nokkelord_forklaring`
tar imot.
"""

from pydantic import BaseModel, Field


class Nokkelord(BaseModel):
    """Et nøkkelord med grunnform og synonymer (AD-7).

    Er `skiller_store_og_sma` sann, matches grunnformen med nøyaktige store og
    små bokstaver i annonsen (FR-20).
    """

    grunnform: str
    synonymer: list[str] = Field(default_factory=list)
    skiller_store_og_sma: bool = False


class Nokkelordresultat(BaseModel):
    """Nøkkelordene fra annonsen som finnes og mangler i CV-en (FR-19, AD-7).

    Listene har grunnformene. `andel` er andelen som er funnet, fra 0 til 1.
    """

    funnet: list[str]
    mangler: list[str]
    andel: float = Field(ge=0, le=1)

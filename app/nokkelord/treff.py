"""Finne nøkkelordene i annonsen og matche dem mot CV-en (FR-19, FR-20, AD-7).

To rene funksjoner uten Django (AD-2):

- `finn_nokkelord(annonse, onskede)` finner nøkkelordene fra `ordliste.json`
  i annonsen og tar med de ønskede nøkkelordene.
- `match(cv_tekst, nokkelord)` sjekker hvilke av dem som står i CV-en.

Reglene står i AD-7. Hele ord er `(?<!\\w)` før og `(?!\\w)` etter skrivemåten,
så C#, C++ og .NET virker, og mellomrom i en skrivemåte matcher `\\s+`. Lengste
treff vinner bare i annonsen, og `skiller_store_og_sma` gjelder bare
grunnformen og bare i annonsen. Tekst og skrivemåter NFKC-normaliseres, så
ligaturer fra PDF («ﬁ») blir vanlige bokstaver, og `’`, `‘`, `ʼ`, `´` og `` ` ``
leses som `'`. Utdata sorteres med `key=str.casefold`.
"""

import functools
import json
import re
import unicodedata
from pathlib import Path

from nokkelord.modeller import Nokkelord, Nokkelordresultat

ORDLISTE = Path(__file__).resolve().parent / "ordliste.json"

_APOSTROFER = str.maketrans({"’": "'", "‘": "'", "ʼ": "'", "´": "'", "`": "'"})


def _rens(tekst: str) -> str:
    """Vanlig apostrof og NFKC, så samme ord alltid ser likt ut.

    Apostrofene byttes først, fordi NFKC gjør `´` om til mellomrom og aksent.
    """
    return unicodedata.normalize("NFKC", tekst.translate(_APOSTROFER))


def _nokkel(tekst: str) -> str:
    """Sammenligningsnøkkel: renset, ett mellomrom mellom ordene, casefold."""
    return " ".join(_rens(tekst).split()).casefold()


@functools.cache
def ordliste() -> tuple[Nokkelord, ...]:
    """Nøkkelordene i `ordliste.json`, lest og validert én gang (AD-7)."""
    data = json.loads(ORDLISTE.read_text(encoding="utf-8"))
    return tuple(Nokkelord.model_validate(oppforing) for oppforing in data["nokkelord"])


@functools.lru_cache(maxsize=1024)
def _monster(skrivemate: str, skiller_store_og_sma: bool) -> re.Pattern[str]:
    """Regex for hele ord, med `\\s+` der skrivemåten har mellomrom (AD-7)."""
    deler = [re.escape(del_) for del_ in _rens(skrivemate).split()]
    flagg = 0 if skiller_store_og_sma else re.IGNORECASE
    return re.compile(r"(?<!\w)" + r"\s+".join(deler) + r"(?!\w)", flagg)


def _skrivemater(ord: Nokkelord, *, i_annonsen: bool) -> list[tuple[str, bool]]:
    """Skrivemåtene til nøkkelordet, med om store og små bokstaver skal skilles.

    Flagget gjelder bare grunnformen og bare i annonsen (FR-20).
    """
    skiller = i_annonsen and ord.skiller_store_og_sma
    alle = [(ord.grunnform, skiller)] + [(synonym, False) for synonym in ord.synonymer]
    return [(skrivemate, flagg) for skrivemate, flagg in alle if skrivemate.strip()]


def finn_nokkelord(annonse: str, onskede: list[str]) -> list[Nokkelord]:
    """Nøkkelordene fra ordlisten som står i annonsen, og de ønskede (FR-19).

    Et treff som ligger inni et lengre treff fra et annet nøkkelord, droppes.
    Et ønsket nøkkelord som er likt en grunnform eller et synonym, blir det
    nøkkelordet fra ordlisten. Ønskede nøkkelord er alltid med og konkurrerer
    ikke om lengste treff.
    """
    tekst = _rens(annonse)
    liste = ordliste()

    treff: list[tuple[int, int, int]] = []  # (start, slutt, indeks i ordlisten)
    for indeks, ord in enumerate(liste):
        for skrivemate, skiller in _skrivemater(ord, i_annonsen=True):
            for funn in _monster(skrivemate, skiller).finditer(tekst):
                treff.append((funn.start(), funn.end(), indeks))

    def ligger_inni_lengre(start: int, slutt: int, indeks: int) -> bool:
        return any(
            annen != indeks and a <= start and slutt <= b and b - a > slutt - start
            for a, b, annen in treff
        )

    valgte: dict[str, Nokkelord] = {}
    for start, slutt, indeks in treff:
        if not ligger_inni_lengre(start, slutt, indeks):
            ord = liste[indeks]
            valgte.setdefault(_nokkel(ord.grunnform), ord)

    oppslag = {
        _nokkel(skrivemate): ord
        for ord in liste
        for skrivemate, _ in _skrivemater(ord, i_annonsen=False)
    }
    for onsket in onskede:
        grunnform = " ".join(unicodedata.normalize("NFC", onsket).split())
        if not grunnform:
            continue
        ord = oppslag.get(_nokkel(grunnform)) or Nokkelord(grunnform=grunnform)
        valgte.setdefault(_nokkel(ord.grunnform), ord)

    resultat = sorted(valgte.values(), key=lambda ord: ord.grunnform.casefold())
    return [ord.model_copy(deep=True) for ord in resultat]


def match(cv_tekst: str, nokkelord: list[Nokkelord]) -> Nokkelordresultat:
    """Hvilke nøkkelord som finnes og mangler i CV-en, og andelen funnet (FR-20).

    Store og små bokstaver ignoreres alltid, og det holder at én skrivemåte
    finnes. Et nøkkelord med samme grunnform som et tidligere telles bare én gang.
    """
    tekst = _rens(cv_tekst)
    funnet: list[str] = []
    mangler: list[str] = []
    sett: set[str] = set()

    for ord in nokkelord:
        nokkel = _nokkel(ord.grunnform)
        if not nokkel or nokkel in sett:
            continue
        sett.add(nokkel)
        finnes = any(
            _monster(skrivemate, False).search(tekst)
            for skrivemate, _ in _skrivemater(ord, i_annonsen=False)
        )
        (funnet if finnes else mangler).append(ord.grunnform)

    totalt = len(funnet) + len(mangler)
    return Nokkelordresultat(
        funnet=sorted(funnet, key=str.casefold),
        mangler=sorted(mangler, key=str.casefold),
        andel=len(funnet) / totalt if totalt else 0.0,
    )

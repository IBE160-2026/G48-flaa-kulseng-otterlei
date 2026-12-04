"""Feiltypene i kjerne (AD-9, AD-20).

- `BrukerFeil` er feilkontrakten mellom tjenester og views (AD-20). Tjenestene
  kaster den med en norsk tekst fra `kjerne/meldinger.py`, og views viser den
  med `form.add_error(None, feil.melding)`.
- `Dekrypteringsfeil` kastes av de krypterte feltene når en verdi ikke kan
  dekrypteres, for eksempel fordi `KRYPTERINGSNOKKEL` er byttet (AD-9).
  Mellomvaren i `kjerne/mellomvare.py` fanger den.
"""


class BrukerFeil(Exception):
    """En feil som skal vises for brukeren. `melding` er teksten som vises."""

    def __init__(self, melding: str) -> None:
        super().__init__(melding)
        self.melding = melding


class Dekrypteringsfeil(Exception):
    """Et kryptert felt kunne ikke dekrypteres med nøkkelen appen har nå."""

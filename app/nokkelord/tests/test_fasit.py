"""SM-6, FR-19, FR-20: finn_nokkelord og match mot fasiten for eksempelpar A, B og C (AD-7, AD-17).

Fasiten leses bare gjennom `ki.eksempelpar.hent_eksempelpar()`, og CV-teksten
med `dokumenter.pdf_innlesing.les_cv()`, slik akseptansekriteriet i story 3.1
sier. Testen ble utsatt til story 4.5 (PR #84) var flettet (deferred-work.md,
issue #98).

Testene bruker ikke databasen og ikke nettverket. De trenger Django-innstillingene,
fordi `hent_eksempelpar` finner mappen i `settings.EKSEMPLER_DIR`. Derfor ligger
de i en egen fil, og `test_treff.py` er fortsatt ren Python.
"""

import pytest

import nokkelord
from dokumenter.pdf_innlesing import les_cv
from ki.eksempelpar import hent_eksempelpar


@pytest.mark.parametrize("par", ["A", "B", "C"])
def test_nokkelordene_stemmer_med_fasiten(par):
    eksempel = hent_eksempelpar(par)
    fasit = eksempel.fasit.nokkelord
    cv_tekst = les_cv(eksempel.cv_fil.name, eksempel.cv_fil.read_bytes())

    funnet_i_annonsen = nokkelord.finn_nokkelord(eksempel.annonse, [])
    resultat = nokkelord.match(cv_tekst, funnet_i_annonsen)

    assert {ord.grunnform for ord in funnet_i_annonsen} == set(fasit.i_annonsen)
    assert set(resultat.funnet) == set(fasit.funnet)
    assert set(resultat.mangler) == set(fasit.mangler)
    assert resultat.andel == pytest.approx(fasit.andel, abs=0.001)


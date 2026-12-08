"""Alle grenser for lengder og størrelser (AD-15).

Skjemaer, maler og tester bruker disse konstantene. Lengder telles etter at
mellomrom først og sist er fjernet. `AVSENDER_MAKS` er ikke med, fordi
brevoppsettet i story 7.4 er kuttet (issue #59, PR #66).
"""

# Stillingsannonsen i tegn (FR-3)
ANNONSE_MIN = 100
ANNONSE_MAKS = 15_000

# CV-filen i byte og CV-teksten i tegn (FR-1, FR-2)
CV_FIL_MAKS_BYTE = 5 * 1024 * 1024
CV_TEKST_MAKS = 30_000

# Antall ønskede nøkkelord (FR-19)
ONSKEDE_NOKKELORD_MAKS = 20

# Den redigerte brevteksten ved eksport i tegn (AD-22)
BREV_MAKS = 30_000

# Passordet i tegn, og ingen andre passordregler (FR-12, AD-11)
PASSORD_MIN = 8

"""Alle norske feiltekster og varsler som tjenestene bruker (AD-5, AD-20, UX-DR31).

Tekstene står ordrett fra EXPERIENCE.md og PRD-en. Ingen andre moduler skriver
feiltekster selv (AD-20). Senere stories legger til sine egne meldinger her.
"""

from kjerne.grenser import (
    ANNONSE_MAKS,
    ANNONSE_MIN,
    BREV_MAKS,
    ONSKEDE_NOKKELORD_MAKS,
    PASSORD_MIN,
)

# KI-varselet på alle sider med KI-tekst (AD-5, NFR-4)
KI_VARSEL = "KI kan gjøre feil – les gjennom før du sender."

# KI-feil (AD-3, AD-4, NFR-5). KI_FEILET brukes for tidsavbrudd, utilgjengelig
# tjeneste og ugyldig svar.
KI_FEILET = (
    "Vi fikk ikke svar fra KI-tjenesten. CV-en og valgene dine er tatt vare på, "
    "så du kan prøve igjen."
)
KI_FORBRUKSGRENSE = (
    "KI-tjenesten tar ikke imot flere forespørsler akkurat nå. Prøv igjen senere, "
    "eller bruk testmodus."
)
KI_UGYLDIG_NOKKEL = (
    "KI-tjenesten godtok ikke API-nøkkelen. Sjekk `ANTHROPIC_API_KEY` i `.env`, "
    "eller fjern den for å bruke testmodus."
)
FORKLARING_FEILET = "Forklaringen kunne ikke lages"
# KI-forklaringen av nøkkelordanalysen i steg 3 (story 4.6, UX-DR17, UX-DR31)
FORKLARING_TITTEL = "Hva betyr nøkkelordanalysen?"
FORKLARING_PROV_IGJEN = "Prøv forklaringen igjen"

# Låsen rundt KI-kallene (AD-12, UX-DR31)
KI_OPPTATT = "Du har allerede en forespørsel som jobber. Vent til den er ferdig."

# Testmodus (FR-11, AD-7)
IKKE_I_TESTMODUS = (
    "Testmodus: KI-svar finnes bare for eksempelparene. Legg inn en API-nøkkel "
    "for å analysere din egen CV."
)
# Eksempel-CV med en annonse som ikke hører til eksempelet (gjennomgangen av
# PR #154). {par} er eksempelet CV-en kommer fra. Ole godkjente teksten
# 2026-12-09.
IKKE_I_TESTMODUS_ANNEN_ANNONSE = (
    "Testmodus: KI-svar finnes bare når CV-en og annonsen kommer fra samme "
    "eksempel. Gå til steg 2 og lim inn annonsen til eksempel {par}, eller legg "
    "inn en API-nøkkel for å bruke en annen annonse."
)

# Lenken etter IKKE_I_TESTMODUS i steg 3 (story 4.3, UX-DR32). Appen kan ikke
# vise README.md selv, så lenken går til avsnittet om KI-modus på GitHub. En
# test sjekker at README har overskriften ankeret peker på.
README_KI_MODUS_TEKST = "Se README"
README_KI_MODUS_URL = (
    "https://github.com/ibe160-2026/g48-flaa-kulseng-otterlei#testmodus-og-ki-modus"
)
README_KI_MODUS_OVERSKRIFT = "### Testmodus og KI-modus"
PROV_EKSEMPEL_A = "Prøv eksempel A"
# Varselet over «Prøv eksempel A» i steg 3, fordi knappen erstatter CV-en og
# sletter analysen (UX-DR11, gjennomgangen av PR #154).
EKSEMPEL_ERSTATTER = "Dette erstatter CV-en din og analysen."
TESTMODUS_EGNE_NOKKELORD = "KI-forklaringen gjelder ikke dine egne nøkkelord i testmodus."

# CV-fila (FR-1, AD-13, UX-DR33). Feiltypene i dokumenter/pdf_innlesing.py
# bruker disse.
FIL_FEIL_TYPE = "Bare PDF og TXT kan lastes opp."
FIL_FOR_STOR = "Filen er større enn 5 MB."
PDF_UTEN_TEKST = (
    "Vi fant ingen tekst i PDF-en. Er den skannet? Prøv en PDF laget fra et "
    "tekstprogram, eller en TXT-fil."
)

# Opplasting av CV-en (FR-1, FR-2, beslutning i spec-en for story 2.2)
CV_FIL_MANGLER = "Velg en PDF- eller TXT-fil."
CV_TEKST_TOM = "Vi fant ingen tekst i fila."
# Grensen er CV_TEKST_MAKS i kjerne/grenser.py. En test sjekker at tallet stemmer.
CV_TEKST_FOR_LANG = (
    "CV-teksten er lengre enn 30 000 tegn. Fjern noe av teksten og prøv igjen."
)

# Rettet CV-tekst og lagret CV i steg 1 (FR-2, UX-DR9, UX-DR11, beslutninger
# i spec-en for story 2.3)
CV_TEKST_TOM_RETTET = "Skriv inn CV-teksten, eller last opp en ny fil."
CV_TEKST_LAGRET = "CV-teksten er lagret."
ANALYSEN_ERSTATTES = "Dette erstatter analysen og utkastet du har nå."

# Steg 2: annonsen, språket og de ønskede nøkkelordene (FR-3, FR-4, UX-DR33,
# story 3.2). Tallene kommer fra kjerne/grenser.py, med mellomrom som
# tusenskille. Ordlyden for nøkkelordene og språket er valgt i spec-en for
# story 3.2, fordi UX-dokumentene ikke har noen.
# Hardt mellomrom (\u00a0) i «15 000», som i tegntelleren, så tallet ikke
# deles over to linjer (gjennomgangen av PR #144).
ANNONSE_FOR_KORT = f"Annonsen må ha minst {ANNONSE_MIN:,} tegn.".replace(",", "\u00a0")
ANNONSE_FOR_LANG = f"Annonsen kan ha maks {ANNONSE_MAKS:,} tegn.".replace(",", "\u00a0")
# Tegnet NUL (\x00) i et tekstfelt. Erstatter Djangos engelske melding (AD-20).
UGYLDIG_TEGN = "Teksten har et tegn som ikke kan brukes. Fjern det og prøv igjen."
FOR_MANGE_NOKKELORD = f"Du kan ha maks {ONSKEDE_NOKKELORD_MAKS} ønskede nøkkelord."
SPRAK_UGYLDIG = "Velg norsk eller engelsk."

# Personvernpåminnelsen rett over «Analyser» i steg 2 (NFR-4, AD-5, UX-DR14).
# I KI-modus står PERSONVERN_LES_MER etter teksten, som lenke til Min konto.
PERSONVERN_PAMINNELSE = (
    "Når du trykker Analyser, sendes CV-teksten og annonsen til KI-tjenesten "
    "(Claude fra Anthropic), også navn og kontaktinformasjon som står i "
    "CV-teksten. E-posten du logger inn med, sendes ikke."
)
PERSONVERN_LES_MER = "Les mer om personvern"
TESTMODUS_PAMINNELSE = "Testmodus: ingenting sendes til KI-tjenesten. Appen bruker lagrede svar."

# Overskriften på gap-analysen i steg 3 (FR-5, UX-DR16, story 4.2)
KRAV_DEKKET = "{dekket} av {totalt} krav dekket"
# Kortet «Hvordan vil du ha søknaden?» i steg 3 (FR-4, UX-DR19, story 5.4).
# Forklaringene til svarformene står ordrett fra EXPERIENCE.md. Tone bruker
# etikettene i kjerne.valg.Tone. Feiltekstene for ugyldige valg er valgt i
# spec-en for story 5.4, fordi UX-dokumentene ikke har noen.
SVARFORM_FULLT_UTKAST = "Fullt utkast – du får et brev du kan bygge videre på"
SVARFORM_KUN_FORSLAG = "Kun forslag – du får punkter, og skriver brevet selv"
SVARFORM_UGYLDIG = "Velg fullt utkast eller kun forslag."
TONE_UGYLDIG = "Velg formell eller uformell."

# «Vil du ha et annet utkast?» i steg 4 (FR-4, UX-DR24, story 5.6). Står rett
# over «Lag nytt brev». Ordlyden er Claudes forslag i spec-en for story 5.6.
NYTT_BREV_ERSTATTER = (
    "Det nye utkastet erstatter dette, og endringene dine i tekstfeltet går tapt."
)

# CV-forslagene i steg 3 (FR-18, UX-DR18, story 6.2). Knappen er sekundær i
# begge tilstander, og bare teksten skifter (Ole 2026-12-09). Merknaden står
# under et forslag der `del_av_cv` ikke finnes ordrett i CV-teksten (issue
# #97). Den ber brukeren sjekke, fordi KI kan ha oppsummert CV-en med egne ord.
CV_FORSLAG_TITTEL = "Forslag til CV-en"
CV_FORSLAG_VIS = "Vis forslag til CV-en"
CV_FORSLAG_NYE = "Lag nye forslag"
CV_FORSLAG_INGEN = "KI fant ingen forslag til CV-en for denne annonsen."
CV_SITAT_IKKE_FUNNET = (
    "Vi fant ikke dette ordrett i CV-en din. Sjekk at forslaget bygger på det "
    "du faktisk har skrevet."
)

# Steg 3 når annonsen ikke har noen kjente nøkkelord (UX-DR17, story 3.3).
# Malen lenker til steg 2.
INGEN_NOKKELORD = (
    "Fant ingen kjente nøkkelord i annonsen. Du kan legge til egne nøkkelord i steg 2."
)

# Siden for dekrypteringsfeil (AD-9, beslutning i spec-en for story 0.4)
DOKUMENTER_ULESELIGE_TITTEL = "Dokumentene dine kan ikke leses"
DOKUMENTER_ULESELIGE_ARSAK = (
    "Dokumentene dine er lagret kryptert, og nøkkelen i app/.env passer ikke til "
    "dem lenger. Det skjer hvis .env er byttet ut eller laget på nytt."
)
DOKUMENTER_ULESELIGE_RAD = (
    "Har du den gamle .env, kan du legge den tilbake. Ellers må dokumentene "
    "slettes og CV-en lastes opp på nytt."
)

# Registrering (FR-12, UX-DR34)
BRUKER_FINNES = "Denne e-posten er allerede registrert."
PASSORD_FOR_KORT = f"Passordet må ha minst {PASSORD_MIN} tegn."
PERSONVERN_MANGLER = "Du må krysse av for at du har lest om personvern."

# Innlogging (FR-13, UX-DR34). Samme melding for feil e-post og feil passord,
# så ingen kan finne ut hvilke e-poster som har konto.
INNLOGGING_FEILET = "Feil e-post eller passord."
OKT_UTLOPT = "Du ble logget ut. Logg inn igjen. Det du limte inn, ble ikke lagret."

# Siden for CSRF-feil (E6 i story 1.2, issue #106). Djangos engelske 403-side
# vises ellers når skjemaet har en utdatert CSRF-nøkkel, for eksempel etter
# innlogging i en annen fane.
CSRF_FEIL_TITTEL = "Siden var for gammel"
CSRF_FEIL_ARSAK = (
    "Skjemaet ble ikke sendt. Det skjer for eksempel når du har logget inn i en "
    "annen fane."
)
CSRF_FEIL_RAD = "Det du skrev inn, ble ikke lagret. Gå tilbake og prøv igjen."

# Kopiere brevet i steg 4 (FR-22, UX-DR22, story 7.1). Malen gir dem til
# static/js/kopier.js som data-attributter, så skriptet ikke har egen tekst.
KOPIER_KNAPP = "Kopier teksten"
KOPIERT = "Kopiert!"
KOPIER_MARKERT = "Teksten er markert. Kopier den med Ctrl+C (Cmd+C på Mac)."

# Laste ned brevet i steg 4 (FR-23, AD-15, AD-20, story 7.2). Grensen telles
# etter at linjeskiftene er normalisert og mellomrom først og sist er fjernet.
BREV_TOMT = "Skriv inn teksten før du laster ned."
BREV_FOR_LANGT = f"Brevet kan ha maks {BREV_MAKS:,} tegn.".replace(",", " ")
# Ukjent eller manglende format fra knappen i kortet «Last ned».
FORMAT_UKJENT = "Velg et format å laste ned."

# Slette konto (FR-17, UX-DR28). Legges inn etter utloggingen, fordi
# FallbackStorage bruker økten når kaka blir for stor, og utloggingen tømmer
# økten (AD-20).
KONTO_SLETTET = "Kontoen din er slettet."

# Slette dokumentene (FR-16, UX-DR28, UX-DR34, beslutninger i spec-en for
# story 2.5). Bekreftelsen står på `/min-konto/slett-dokumenter/`, og
# DOKUMENTER_SLETTET vises over opplastingen i steg 1 etterpå.
DOKUMENTER_SLETT_BEKREFTELSE = (
    "Er du sikker? CV-en, annonsen og resultatet slettes, og det kan ikke angres. "
    "Kontoen din beholdes."
)
DOKUMENTER_SLETTET = "Dokumentene dine er slettet."

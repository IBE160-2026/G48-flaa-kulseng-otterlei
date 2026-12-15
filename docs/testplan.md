# Testplan: manuelle sjekker

Det `pytest` ikke kan måle, sjekkes for hånd i nettleseren og føres her, med dato, hvem som sjekket og resultat (AD-17, PRD §9). De automatiske testene kjøres med `pytest` fra `app/` (se README).

Hver story som trenger manuelle sjekker, får sin egen seksjon. En rad står som «ikke kjørt» til noen i gruppa har sjekket den.

## Story 0.3: Felles sideramme og designtokens

**Hva:** startsiden på `/` (NFR-7, UX-DR5, UX-DR6, UX-DR36). Fra story 2.2 finnes ikke startsiden lenger: `/` sender til Logg inn når du ikke er logget inn, og til steg 1 (`/cv/`) når du er det. Resultatene under er fra startsiden før 2.2. Skal sjekkene kjøres på nytt, brukes Logg inn eller `/cv/`.

**Oppsett:** start appen etter README (`python manage.py runserver` fra `app/`, uten API-nøkkel, så testmodus er på), og åpne <http://localhost:8000> i Chrome, Firefox eller Safari. Bredden settes med utviklerverktøyene (enhetsmodus), og zoom med Ctrl/Cmd og +.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| 320 px bredde | Sett bredden til 320 px i enhetsmodus | Ingen vannrett rulling. Banneret, topplinjen og teksten brytes pent | 2026-12-02 | Haakon (Chrome 158, Windows 11) | ok |
| 200 % zoom | Vanlig vindu på 1280 px, zoom til 200 % | Ingen vannrett rulling, ingen tekst kuttes eller overlapper | 2026-12-02 | Haakon (Chrome 158, Windows 11) | ok |
| Trykkflater 44 × 44 px | Trykk Tab én gang og mål «Hopp til innhold» med inspektøren | Minst 44 × 44 px. Knappene og lenkene på stegsidene sjekkes i storyene som lager dem | 2026-12-02 | Haakon (Chrome 158, Windows 11) | ok, 148 × 49 px (målt med `getBoundingClientRect()`) |
| Fokusring og «Hopp til innhold» | Last siden og trykk Tab. Startsiden beholder vanlig fokus (`skjema.js` flytter fokus til overskriften bare på stegsider) | Første Tab viser «Hopp til innhold» øverst til venstre med en blågrønn ring (2 px, 2 px avstand). Enter flytter til innholdet | 2026-12-02 | Haakon (Chrome 158, Windows 11) | ok |
| Mørk modus | Slå på mørk modus i operativsystemet, eller i utviklerverktøyene (Rendering, `prefers-color-scheme: dark`) | Mørk bakgrunn og lys tekst. Banneret har mørk infoflate og lesbar tekst | 2026-12-02 | Haakon (Chrome 158, Windows 11) | ok |
| Tvungne farger | Windows: slå på kontrasttema. Chrome: Rendering, `forced-colors: active` | All tekst er lesbar, og fokus vises med en ring | 2026-12-02 | Haakon (Chrome 158, Windows 11) | ok, ekte kontrasttema «Night sky» i Windows |
| Uten JavaScript | Slå av JavaScript i utviklerverktøyene (Chrome: Ctrl/Cmd+Shift+P, «Disable JavaScript») og last siden på nytt | Siden ser lik ut, banneret og teksten vises, og «Hopp til innhold» virker (UX-DR36) | 2026-12-02 | Haakon (Chrome 158, Windows 11) | ok, siden ser lik ut (Tab og Enter ikke prøvd uten JavaScript) |
| Ingen forespørsler til andre domener | Fanen Nettverk i utviklerverktøyene, last siden på nytt | Bare `localhost` (siden, `tokens.css`, `komponenter.css`, `skjema.js`). Ingen feil i konsollen | 2026-12-02 | Haakon (Chrome 158, Windows 11) | ok, fire forespørsler med 200 og ingen feil i konsollen |

Resultatene kommer fra Haakons gjennomgang av PR #62. Firefox og Safari er ikke sjekket.

**Venter på første side med KI-knapp eller skjema (Epic 2–4).** Startsiden hadde verken skjema eller KI-knapp. Fra story 2.2 er `/cv/` (steg 1) den første stegsiden med skjema, så fokus til feiloppsummeringen kan sjekkes der. Sjekkene av KI-knappen ventet på steg 2 (Epic 3–4), og er kjørt 2026-12-12 på «Analyser» i steg 2. Det finnes ingen testløper for JavaScript, så de sjekkes for hånd.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Venteknappen | Trykk en knapp med `data-ki` (for eksempel «Analyser») | Knappen viser «Jobber …» med en indikator, beholder fargene og har `aria-disabled="true"` | 2026-12-12 | Henrik (Chrome 158, macOS 27.2.1) | bestått på «Analyser» i steg 2, i testmodus med nettverket bremset til 3G. Knappen viste «Jobber …» med hjulet. Konsollen viste før og etter trykket: `aria-disabled` gikk fra ingen verdi til `true`, indikatoren kom, og bakgrunnen `rgb(92, 194, 187)` og tekstfargen `rgb(14, 20, 21)` var de samme (mørk modus) |
| Dobbeltklikk stoppes | Dobbeltklikk knappen og se i fanen Nettverk | Bare én `POST` sendes | 2026-12-12 | Henrik (Chrome 158, macOS 27.2.1) | bestått på «Analyser» i steg 2, i testmodus med nettverket bremset til 3G. Fanen Nettverk (filter `method:POST`) viste én `POST` til `analyse/` (302), og serverloggen hadde også bare én |
| `aria-live` | Trykk knappen med skjermleser på (VoiceOver eller NVDA) | Skjermleseren leser «Jobber … Dette tar vanligvis 10–30 sekunder.» | 2026-12-12 | Henrik (VoiceOver i Chrome 158, macOS 27.2.1) | bestått på «Analyser» i steg 2, i testmodus. Nettverket ble bremset med en egen profil på 10 sekunders forsinkelse, så siden ikke byttet før meldingen var lest. VoiceOver leste «Jobber … Dette tar vanligvis 10–30 sekunder.» |
| Fokus til feiloppsummeringen | Logg inn, åpne `/cv/` og last opp en `.docx` (endre «Filtype» i filvelgeren til alle filer) | Boksen «Noe må rettes» får fokus med fokusring og viser «Bare PDF og TXT kan lastes opp.». Feilen gjelder hele skjemaet (`add_error(None, …)`, AD-20) og har derfor ingen lenke. Lenker til feltene sjekkes i 1.1 «Feil vises og får fokus» | 2026-12-11 | Ole (Safari 17.6, macOS 14.6.1) og Haakon (Chrome, Windows 11) | Ole: bestått. Boksen får fokus, og feilen er riktig. «Forventet» lovet før lenker til feltene, men feilen for filtype har ingen lenke. Det samme skjedde i visningsfeltet i VS Code. Haakon: bestått, kjørt på nytt 2026-12-13 etter Oles «Forventet». Boksen viste «Bare PDF og TXT kan lastes opp.» med synlig fokusring, og Tab flyttet fokuset videre til filvelgeren («Choose file») |

## Story 1.1: Registrere konto

**Hva:** registreringen på `/registrer/` og personvernsiden `/personvern/` i nettleseren, også bare med tastatur (FR-12, NFR-4, UX-DR26, UX-DR29, UX-DR36). De automatiske testene står i `kontoer/tests/test_registrering.py`.

**Oppsett:** start appen etter README og åpne <http://localhost:8000>. Bruk bare oppdiktede e-poster, for eksempel `emma@eksempel.no`. Vil du prøve på nytt med samme e-post, sletter du kontoen i Min konto først (story 1.4) eller bruker en ny adresse.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Vellykket registrering | Åpne <http://localhost:8000> (du havner på Logg inn) og trykk «Har du ikke en konto? Registrer deg». Fyll inn e-post, et passord på minst 8 tegn og kryss av. Trykk «Registrer» | Du kommer til steg 1 (før story 2.2: Min konto). Min konto i topplinjen viser e-posten med små bokstaver | 2026-12-08 | Haakon | ok |
| Bare tastatur | Last `/registrer/` og bruk bare Tab, Shift+Tab, mellomrom og Enter | Rekkefølgen er E-post, Passord, avkrysningen, lenken til personvern og «Registrer». Fokusringen synes på alt. Mellomrom krysser av, og Enter på «Registrer» sender skjemaet | 2026-12-08 | Haakon | ok |
| Feil vises og får fokus | Registrer med et passord på 7 tegn og uten avkrysning (fyll inn e-posten, så nettleseren ikke stopper skjemaet) | Tittelen starter med «Feil: ». «Noe må rettes» får fokus og viser begge feilene. Lenkene i boksen flytter fokus til feltet. Feilen står også under feltet, og passordfeltet er tomt | 2026-12-08 | Haakon | ok |
| Dobbel e-post | Registrer samme e-post på nytt med store bokstaver i et privat vindu (så du ikke er logget inn) | «Denne e-posten er allerede registrert.» ved feltet og i boksen | 2026-12-08 | Haakon | ok |
| Avkrysningen | Mål avkrysningen og etiketten med inspektøren, og trykk på etiketten | Boksen og etiketten er til sammen minst 44 px høye, og et trykk på etiketten krysser av | 2026-12-08 | Haakon | ok |
| Personvernsiden | Trykk «Les hvordan appen behandler CV-en din» uten å være logget inn | Siden åpnes og forklarer hva som lagres, hvor lenge, hva som sendes til KI, navn og kontaktinformasjon i CV-teksten, at KI-tjenesten er Claude fra Anthropic, hva Anthropic gjør med det som sendes (ikke trening, slettes innen 30 dager), hva som slettes av seg selv (ny CV, rettet CV-tekst, ny analyse og «Start ny søknad»), og at dokumentene kan slettes mens kontoen beholdes, eller hele kontoen kan slettes | 2026-12-11 | Ole (Safari 17.6, macOS 14.6.1) og Haakon (Chrome, Windows 11) | Ole: bestått. Siden åpnes i et privat vindu uten innlogging, og alle åtte punktene står i den nye teksten. Haakon: ok, med den nye teksten (kjørt 2026-12-08 av Haakon med den gamle teksten, ok) |
| 320 px og mørk modus | Sett bredden til 320 px, og slå på mørk modus | Ingen vannrett rulling. Feltene, avkrysningen og feilene er lesbare | 2026-12-08 | Haakon | ok |

## Story 1.2: Logge inn og ut

**Hva:** Logg inn på `/logg-inn/`, Logg ut i topplinjen og meldingen om utløpt økt i nettleseren, også bare med tastatur og med tilbakeknappen (FR-13, FR-14, UX-DR3, UX-DR34). De automatiske testene står i `kontoer/tests/test_innlogging.py`, `kjerne/tests/test_utlopt_okt.py`, `kjerne/tests/test_topplinje.py` og `kjerne/tests/test_csrf_feil.py`.

**Oppsett:** start appen etter README og lag en konto med en oppdiktet e-post, for eksempel `emma@eksempel.no`. Logg ut før sjekkene som starter utlogget.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Vellykket innlogging | Åpne <http://localhost:8000> (du havner på Logg inn), skriv e-posten med store bokstaver og et mellomrom først, og riktig passord. Trykk «Logg inn» | Du kommer til steg 1 (før story 2.2: Min konto). Topplinjen viser «Min konto» og «Logg ut» til høyre | 2026-12-08 | Haakon | ok |
| Feil passord og ukjent e-post | Logg inn med feil passord, og så med en e-post som ikke finnes | Begge gangene: tittelen starter med «Feil: », og «Noe må rettes» viser «Feil e-post eller passord.». Passordfeltet er tomt | 2026-12-08 | Haakon | ok |
| Bare tastatur | Last `/logg-inn/` og bruk bare Tab, Shift+Tab og Enter. Logg inn, og gå så med Tab til «Logg ut» og trykk Enter | Rekkefølgen starter med «Hopp til innhold», og i skjemaet er den E-post, Passord, «Logg inn» og lenken til registreringen. Fokusringen synes på alt. Enter på «Logg ut» logger ut og sender til Logg inn | 2026-12-08 | Haakon | ok |
| Tilbakeknappen etter utlogging | Logg inn, åpne Min konto, trykk «Logg ut», og trykk så tilbakeknappen i nettleseren | Nettleseren viser ikke Min konto fra hurtigbufferen. Du sendes til Logg inn, og e-posten din vises ikke | 2026-12-08 | Haakon | ok |
| Utløpt økt | Logg inn, og slett kaka `sessionid` i nettleseren og erstatt den med en tilfeldig verdi (Utviklerverktøy → Application → Cookies), eller slett økten i databasen. Last Min konto på nytt | Du kommer til Logg inn med «Du ble logget ut. Logg inn igjen. Det du limte inn, ble ikke lagret.». Last siden på nytt: meldingen er borte | 2026-12-08 | Haakon | ok |
| Uten økt | Åpne `/min-konto/` i et privat vindu | Du kommer til Logg inn uten melding | 2026-12-08 | Haakon | ok |
| Topplinjen, 320 px og 44 px | Logg inn, sett bredden til 320 px og mål «Min konto» og «Logg ut» med inspektøren | Begge står til høyre (eller på egen linje) uten hamburgermeny og uten vannrett rulling. Hver er minst 44 px høy. «Logg ut» ser ut som en lenke | 2026-12-08 | Haakon | ok |
| Mørk modus | Slå på mørk modus og se på Logg inn, topplinjen og meldingen om utløpt økt | Teksten og lenkene er lesbare | 2026-12-08 | Haakon | ok |
| Logg inn i to faner (issue #106) | Logg ut, og åpne Logg inn i to faner. Logg inn i den ene. Gå til den andre fanen, fyll inn e-post og passord, og trykk «Logg inn» | Siden «Siden var for gammel» med forklaringen og lenken «Tilbake til Søknadshjelpen», ikke Djangos engelske side. Topplinjen viser «Min konto» og «Logg ut». Lenken går til steget ditt, og «Logg ut» på siden logger ut | 2026-12-11 | Ole (Safari 17.6, macOS 14.6.1) og Haakon (Chrome, Windows 11) | Ole: bestått. Den norske siden med forklaringen, og «Min konto» og «Logg ut» i topplinjen. Lenken gikk til steg 1, og «Logg ut» logget ut. Haakon: ok |

## Story 1.3: Min konto med personverninformasjon

**Hva:** at Min konto viser e-posten og personverntekst fra maldelen `kontoer/personvern.html` (NFR-4, UX-DR27). De automatiske testene står i `kontoer/tests/test_min_konto.py`.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Min konto | Logg inn og trykk «Min konto» i topplinjen | E-posten din står øverst, og under står den samme teksten som på `/personvern/`, med overskriftene «Hva appen lagrer», «Hvor lenge det lagres», «Hva som sendes til KI-tjenesten», «Navn og kontaktinformasjon i CV-en» og «Slette dokumenter og konto» (het «Slette alt» før PR #141). Knappene for sletting står under teksten | 2026-12-11 | Ole (Safari 17.6, macOS 14.6.1) og Haakon (Chrome, Windows 11) | Ole: bestått. E-posten står øverst, og den nye teksten og de fem overskriftene står under. Knappene står under teksten. Haakon: ok, med den nye teksten (kjørt 2026-12-08 av Haakon med den gamle teksten, ok) |
| Overskriftene i Min konto (issue #106) | Logg inn, åpne Min konto og list overskriftene med en skjermleser (NVDA eller VoiceOver) eller i tilgjengelighetstreet i utviklerverktøyene | «Personvern» er h2, og de fem overskriftene fra personverntekst står som h3 under den. Deretter kommer «Slett mine dokumenter» og «Slett konto» som h2 | 2026-12-11 | Ole (VoiceOver i Safari 17.6, macOS 14.6.1), Haakon (Chrome, Windows 11) og Claude | Ole: bestått. Rotoren (VO+U, «Overskrifter») leste «Min konto» som nivå 1, «Personvern» som nivå 2, de fem overskriftene fra personverntekst som nivå 3, og «Slett mine dokumenter» og «Slett konto» som nivå 2. Haakon og Claude: ok for nivåene. Claude listet overskriftene i HTML-en fra appen (h2 «Personvern», fem h3 under, og h2 for de to slettingene). Haakon så at h3 er like stor som h2 på skjermen, fordi h3 ikke har egen stil. Issue #196 |
| Personverntekst etter Epic 4 og 6 (issue #155) | Les `/personvern/` og sjekk at det som står om hva som lagres, sendes til KI og slettes, stemmer med appen etter gap-analysen, KI-forklaringen og CV-forslagene | Teksten stemmer med appen | 2026-12-10 | Ole (med Claude) | Bestått etter retting: Claude sjekket påstandene mot koden og fant at de ønskede nøkkelordene sendes til Claude i KI-modus (i KI-forklaringen), men ikke var nevnt. Ole valgte å legge dem til i «Hva som sendes til KI-tjenesten». Ole leste alle fem delene: «ja jeg fikk lest dem, ser greit ut» |

## Story 1.4: Slette konto

**Hva:** «Slett konto» i Min konto, bekreftelsessiden `/min-konto/slett-konto/` og meldingen etterpå i nettleseren, også bare med tastatur og med tilbakeknappen (FR-17, UX-DR28). De automatiske testene står i `kontoer/tests/test_slett_konto.py` og `tests/test_slett_konto_data.py`.

**Oppsett:** start appen etter README og lag en konto med en oppdiktet e-post, for eksempel `emma@eksempel.no`. Kontoen slettes i sjekkene, så lag en ny før hver sjekk som sletter.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Hele flyten | Logg inn, åpne Min konto og trykk den grå knappen «Slett konto» nederst. Trykk den røde knappen «Slett konto» på neste side | Bekreftelsessiden har overskriften «Slett konto» og teksten «Er du sikker? Dette kan ikke angres. …». Etter slettingen kommer du til Logg inn med «Kontoen din er slettet.». Innlogging med samme e-post og passord gir «Feil e-post eller passord.», og e-posten kan registreres på nytt | 2026-12-08 | Haakon | ok |
| Avbryt | Åpne bekreftelsessiden og trykk «Avbryt» | Du kommer tilbake til Min konto, fortsatt innlogget. Ingenting er slettet | 2026-12-08 | Haakon | ok |
| Bare tastatur | Fra Min konto: gå med Tab til «Slett konto» og trykk Enter. På bekreftelsessiden: Tab til «Avbryt» og så til den røde knappen | Fokusringen synes på lenken og begge knappene. Enter på «Avbryt» går til Min konto, og Enter på den røde knappen sletter kontoen | 2026-12-08 | Haakon | ok |
| 320 px | Sett bredden til 320 px og se på seksjonen «Slett konto» i Min konto og på bekreftelsessiden | Ingen vannrett rulling. Knappene er minst 44 px høye og brytes pent | 2026-12-08 | Haakon | ok |
| Mørk modus | Slå på mørk modus og se på Min konto, bekreftelsessiden og meldingen på Logg inn | Teksten, den grå og den røde knappen og meldingen er lesbare | 2026-12-08 | Haakon | ok |
| Tilbakeknappen etter sletting | Slett kontoen, og trykk tilbakeknappen i nettleseren én eller flere ganger, til Min konto og bekreftelsessiden | Nettleseren viser ikke sidene fra hurtigbufferen. Du sendes til Logg inn, og e-posten vises ikke | 2026-12-08 | Haakon | ok |

## Story 2.1: Lese CV-teksten fra PDF og TXT

**Hva:** at CV-teksten fra `les_cv()` inneholder alle fakta i `fakta_i_cv` i fasiten for A, B og C (SM-2, AD-17). Fasiten er skrevet med egne ord, så det kan ikke sjekkes med en test. Ordrekkefølgen og kolonnene i C sjekkes automatisk i `dokumenter/tests/test_pdf_innlesing.py`. D har samme CV som A, og sjekken av `fakta_i_cv` for D venter på `Fasit` i story 4.5 (issue #84).

**Oppsett:** med miljøet aktivert, fra `app/`, skriv ut CV-teksten for ett par om gangen (bytt `C/cv.pdf` med `A/cv.pdf` eller `B/cv.txt`):

```
python -X utf8 manage.py shell -c "from pathlib import Path; from dokumenter.pdf_innlesing import les_cv; f = Path('testdata/eksempler/C/cv.pdf'); print(les_cv(f.name, f.read_bytes()))"
```

Gå gjennom hvert punkt i `fakta_i_cv` i `testdata/eksempler/<par>/fasit.json`, og se at opplysningen står i teksten.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Fakta i CV A | Kommandoen over med `A/cv.pdf` | Alle 14 punktene i `fakta_i_cv` finnes i teksten | 2026-12-07 | Haakon (Windows 11, utskrift fra `les_cv`) | ok, alle 14 |
| Fakta i CV B | Kommandoen over med `B/cv.txt` | Alle 14 punktene i `fakta_i_cv` finnes i teksten | 2026-12-07 | Haakon (Windows 11, utskrift fra `les_cv`) | ok, alle 14 |
| Fakta i CV C | Kommandoen over med `C/cv.pdf` | Alle 14 punktene i `fakta_i_cv` finnes i teksten, og venstre kolonne (ferdigheter, språk, interesser) står samlet, ikke blandet med høyre | 2026-12-07 | Haakon (Windows 11, utskrift fra `les_cv`) | ok, alle 14. Venstre kolonne står samlet før høyre |

Claude skrev ut teksten og foreslo hvilken linje hvert punkt står på. Haakon kontrollerte koblingene (sesjonsloggen `.logs/haakon-ro/990-2026-12-07-16-45-00-story-2-1.md`).

## Story 2.2: Laste opp CV og se teksten

**Hva:** opplasting av CV A, B og C i steg 1 på `/cv/` i nettleseren, og at `/`, innlogging og registrering havner i steg 1 (FR-1, FR-2, FR-13, UX-DR8, UX-DR29, UX-DR35). De automatiske testene står i `dokumenter/tests/test_views.py`, `dokumenter/tests/test_tjenester.py`, `analyse/tests/test_views.py` og `analyse/tests/test_tjenester.py`.

**Oppsett:** start appen etter README og lag en konto med en oppdiktet e-post, for eksempel `emma@eksempel.no`. CV-filene ligger i `app/testdata/eksempler/A/cv.pdf`, `B/cv.txt` og `C/cv.pdf`.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| `/` uten innlogging | Åpne <http://localhost:8000> i et privat vindu | Du kommer til Logg inn, som lenker til registreringen | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Registrering havner i steg 1 | Registrer en ny konto | Du kommer til «Hvilken CV vil du bruke?» på `/cv/`. Fremdriftslinjen viser steg 1 som aktivt og resten som låst | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Innlogging havner i steg 1 | Logg ut og logg inn igjen | Du kommer til `/cv/` | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Last opp A | Velg `A/cv.pdf` og trykk «Last opp» | Siden lastes på nytt med «Vil du bruke cv.pdf?». Under «Sjekk at teksten ble riktig» står CV-teksten til Emma Haugen i et tekstfelt du kan skrive i | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Last opp B | Velg `B/cv.txt` og trykk «Last opp» | Teksten til Sofie Lunde erstatter den forrige, med æ, ø og å riktig | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Last opp C | Velg `C/cv.pdf` og trykk «Last opp» | Teksten vises, og venstre kolonne står samlet før høyre | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Oppdater etter opplasting | Trykk F5 etter en opplasting | Nettleseren spør ikke om å sende skjemaet på nytt (Post/Redirect/Get) | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Feil filtype | Velg en `.docx` eller et bilde (endre «Filtype» i filvelgeren til alle filer) | «Noe må rettes» får fokus og viser «Bare PDF og TXT kan lastes opp.». Tittelen starter med «Feil: » | 2026-12-11 | Haakon (Chrome, Windows 11) | ok, med en oppdiktet `.docx` |
| Fil over 5 MB | Lag en TXT eller PDF over 5 MB (for eksempel en lang tekstfil) og last den opp | «Noe må rettes» med «Filen er større enn 5 MB.». Ikke en feilside med 400, og forbindelsen brytes ikke | 2026-12-11 | Haakon (Chrome, Windows 11) | ok, med en TXT på 6,6 MB |
| TXT lagret som UTF-16 | Lagre en tekstfil i Notisblokk med koding «UTF-16 LE» (eldre versjoner: «Unicode») og last den opp | «Bare PDF og TXT kan lastes opp.» | 2026-12-11 | Haakon (Chrome, Windows 11) | ok, fil laget av Claude med koding UTF-16 LE |
| PDF uten tekst | Last opp en skannet PDF, eller en PDF med bare et bilde | «Vi fant ingen tekst i PDF-en. Er den skannet? Prøv en PDF laget fra et tekstprogram, eller en TXT-fil.» | 2026-12-11 | Haakon (Chrome, Windows 11) | ok, med en PDF med én tom side laget av Claude |
| Ingen fil | Trykk «Last opp» uten å velge fil | Nettleseren stopper skjemaet, fordi feltet har `required`. Meldingen «Velg en PDF- eller TXT-fil.» fra tjeneren testes automatisk (`test_ingen_fil_gir_feil_som_lenker_til_feltet`) | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Bare tastatur | Last `/cv/` uten CV (eller `/cv/?ny=1`) og bruk Tab, mellomrom og Enter | Rekkefølgen er filfeltet og «Last opp» (med CV: «Tilbake» før «Last opp»). Mellomrom åpner filvelgeren. Fokusringen synes på alt | 2026-12-11 | Haakon (Chrome, Windows 11) | ok, på `/cv/?ny=1` med lagret CV |
| Appnavnet | Trykk «Søknadshjelpen» i topplinjen | Du kommer til `/cv/` | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| 320 px og mørk modus | Sett bredden til 320 px, og slå på mørk modus | Ingen vannrett rulling. Filfeltet, knappen og tekstfeltet er lesbare | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |

Fra story 2.3 viser `/cv/` den lagrede CV-en med «Vil du bruke …?» i stedet for opplastingen når du har en CV. Sjekkene over som laster opp en ny fil, starter da med «Last opp ny».

## Story 2.3: Rette CV-teksten og bruke en lagret CV

**Hva:** at CV-teksten kan rettes og lagres, at en lagret CV tilbys når du kommer tilbake, og at «Last opp ny» virker (FR-2, UX-DR9, UX-DR11, UX-DR35). Varselet når en analyse finnes, kan ikke sjekkes i nettleseren før Epic 4 lager analyser, og testes automatisk i `analyse/tests/test_views.py`. De automatiske testene står i `dokumenter/tests/test_views.py`, `dokumenter/tests/test_tjenester.py`, `analyse/tests/test_views.py` og `analyse/tests/test_tjenester.py`.

**Oppsett:** som for story 2.2. Last opp `B/cv.txt` først.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Lagret CV | Åpne `/cv/` etter opplastingen | «Vil du bruke cv.txt?» med teksten under «Sjekk at teksten ble riktig», hovedknappen «Bruk denne og gå videre» og «Last opp ny». Ikke filfeltet | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Rette teksten | Endre et ord i tekstfeltet og trykk «Bruk denne og gå videre» | Siden lastes på nytt med «CV-teksten er lagret.» og den rettede teksten. F5 sender ikke skjemaet på nytt | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Logge inn på nytt | Logg ut og logg inn igjen | «Vil du bruke cv.txt?» med den rettede teksten | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Tom tekst | Slett all teksten og trykk «Bruk denne og gå videre» | Nettleseren stopper skjemaet, fordi feltet har `required`. Med bare mellomrom: «Noe må rettes» med «Skriv inn CV-teksten, eller last opp en ny fil.», og den lagrede teksten er uendret | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| For lang tekst | Lim inn over 30 000 tegn og trykk «Bruk denne og gå videre» | «Noe må rettes» med «CV-teksten er lengre enn 30 000 tegn. Fjern noe av teksten og prøv igjen.». Teksten du limte inn, står fortsatt i feltet | 2026-12-11 | Haakon (Chrome, Windows 11) | ok, med 31 000 tegn limt inn |
| Last opp ny | Trykk «Last opp ny» | «Hvilken CV vil du bruke?» med filfeltet og «Tilbake». «Tilbake» viser den lagrede CV-en igjen, uendret | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Ny fil | Trykk «Last opp ny», velg `A/cv.pdf` og trykk «Last opp» | «Vil du bruke cv.pdf?» med teksten til Emma Haugen | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Feil ved ny fil | Trykk «Last opp ny» og last opp en `.docx` | «Bare PDF og TXT kan lastes opp.» i opplastingen, med «Tilbake». Den lagrede CV-en finnes fortsatt | 2026-12-11 | Haakon (Chrome, Windows 11) | ok, med en oppdiktet `.docx` |
| Bare tastatur | Last `/cv/` med en lagret CV og bruk Tab | Rekkefølgen er tekstfeltet, «Last opp ny» og «Bruk denne og gå videre». Fokusringen synes på alt | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |

## Story 2.4: Prøve med eksempel A, B eller C

**Hva:** eksempelknappene A, B og C i steg 1 i testmodus, og at teksten fra to-kolonne-CV-en C vises riktig (FR-9, FR-10, UX-DR10, UX-DR35). De automatiske testene står i `analyse/tests/test_eksempel.py`.

**Oppsett:** start appen i testmodus etter README (tom `ANTHROPIC_API_KEY`) og lag en ny konto med en oppdiktet e-post.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Knappene | Åpne `/cv/` uten CV | Under «Last opp» står «… eller prøv med et eksempel:» med knappene A, B og C | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Velg C | Trykk C | «Vil du bruke cv.pdf?» med teksten til Jonas Eide. Venstre kolonne (FERDIGHETER, SPRÅK, INTERESSER) står samlet før PROFIL. Ingen egen melding. F5 sender ikke skjemaet på nytt | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Velg A | Trykk «Last opp ny», så A | «Vil du bruke cv.pdf?» med teksten til Emma Haugen | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Velg B | Trykk «Last opp ny», så B | «Vil du bruke cv.txt?» med teksten til Sofie Lunde, med æ, ø og å riktig | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Lagret CV | Åpne `/cv/` med en CV | Ingen eksempelknapper, bare «Vil du bruke …?» | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| KI-modus | Sett `TESTMODUS=false` og en oppdiktet API-nøkkel (for eksempel `sk-ant-oppdiktet`) i `app/.env`, start på nytt og åpne `/cv/?ny=1`. En oppdiktet nøkkel holder, fordi siden ikke kaller Claude | Ingen eksempelknapper og ikke noe testmodus-banner | 2026-12-11 | Haakon (Chrome, Windows 11) | ok, med den oppdiktede nøkkelen `sk-ant-oppdiktet` |
| Bare tastatur | Åpne `/cv/` uten CV i testmodus og bruk Tab | Rekkefølgen er filfeltet, «Last opp», A, B og C. Skjermleseren leser knappene som «Prøv med eksempel A» osv. Fokusringen synes på alt | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Bare tastatur med CV | Åpne `/cv/?ny=1` med en lagret CV i testmodus og bruk Tab | Rekkefølgen er filfeltet, «Tilbake», «Last opp», A, B og C | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Varsel ved «Last opp ny» | Trykk A, «Bruk denne og gå videre» og «Analyser». Gå til steg 1 med fremdriftslinjen og trykk «Last opp ny» | «Dette erstatter analysen og utkastet du har nå.» står under innledningen, over opplastingen og eksempelknappene. Dekket av den automatiske testen `test_varselet_star_over_opplastingen_og_knappene_med_analyse` i `analyse/tests/test_eksempel.py` | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| 320 px | Sett bredden til 320 px | Teksten og knappene brytes uten vannrett rulling | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |

## Story 2.5: Slette dokumentene mine

**Hva:** «Slett mine dokumenter» i Min konto og på siden for dekrypteringsfeil, bekreftelsessiden `/min-konto/slett-dokumenter/` og meldingen i steg 1 etterpå, også bare med tastatur (FR-16, UX-DR28, UX-DR34). De automatiske testene står i `dokumenter/tests/test_slett_dokumenter.py`, `dokumenter/tests/test_tjenester.py` og `analyse/tests/test_slett_dokumenter.py`.

**Oppsett:** start appen i testmodus etter README, lag en konto med en oppdiktet e-post og trykk A i steg 1, så kontoen har en CV.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Min konto | Åpne Min konto | Seksjonen «Slett mine dokumenter» med en grå knapp står over «Slett konto» | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Hele flyten | Trykk «Slett mine dokumenter» i Min konto, og så den røde knappen «Slett mine dokumenter» | Bekreftelsessiden har overskriften «Slett mine dokumenter» og teksten «Er du sikker? CV-en, annonsen og resultatet slettes, og det kan ikke angres. Kontoen din beholdes.». Etterpå kommer du til steg 1 med «Dokumentene dine er slettet.» over «Hvilken CV vil du bruke?». Du er fortsatt innlogget, og Min konto viser e-posten din | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Avbryt | Åpne bekreftelsessiden og trykk «Avbryt» | Du kommer tilbake til Min konto. CV-en finnes fortsatt i steg 1 | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Uten CV | Slett dokumentene, og åpne `/min-konto/slett-dokumenter/` igjen og trykk den røde knappen | Samme melding i steg 1, ingen feilside | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Dokumenter som ikke kan leses | Ta en kopi av `app/.env`. Stopp serveren, bytt `KRYPTERINGSNOKKEL` i `app/.env` med en ny nøkkel fra `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`, og start på nytt. Åpne `/cv/`, trykk «Slett mine dokumenter» og så den røde knappen. Legg tilbake kopien av `.env` og start på nytt før du laster opp noe, så det ikke blir liggende nye dokumenter som ikke kan leses med den riktige nøkkelen. Har du lastet opp med den nye nøkkelen, sletter du dokumentene igjen etter at kopien er lagt tilbake | `/cv/` sender deg til «Dokumentene dine kan ikke leses» med knappen «Slett mine dokumenter». Etter slettingen er du i steg 1 med «Dokumentene dine er slettet.» | 2026-12-11 | Haakon (Chrome, Windows 11) | ok. Claude byttet `KRYPTERINGSNOKKEL` og satte den riktige tilbake etterpå. `/cv/` sendte til «Dokumentene dine kan ikke leses», og etter slettingen var kontoen uten CV |
| Besøkende | Logg ut og åpne `/dokumenter-kan-ikke-leses/` | Ingen knapp for å slette | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Bare tastatur | Fra Min konto: gå med Tab til «Slett mine dokumenter» og trykk Enter. På bekreftelsessiden: Tab til «Avbryt» og så til den røde knappen | Fokusringen synes på lenken og begge knappene. Enter på den røde knappen sletter dokumentene | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| 320 px | Sett bredden til 320 px og se på Min konto og bekreftelsessiden | Ingen vannrett rulling. Knappene er minst 44 px høye og brytes pent | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Tilbakeknappen etter sletting | Slett dokumentene, og trykk tilbakeknappen i nettleseren én eller flere ganger, til bekreftelsessiden og steg 1 med CV-en | Nettleseren viser ikke sidene fra hurtigbufferen. Steg 1 viser ikke den slettede CV-teksten, og bekreftelsessiden lastes på nytt uten å slette noe før du trykker den røde knappen igjen | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Analyse, brev og CV-forbedring | Lag en analyse med «Analyser» i steg 2, og slett dokumentene fra Min konto | Alt slettes, og kontoen finnes. Dekket av de automatiske testene i `analyse/tests/test_slett_dokumenter.py` | 2026-12-11 | Haakon (Chrome, Windows 11) | ok. Analyse og brev for eksempel A ble laget og slettet fra Min konto. Claude sjekket databasen etterpå: kontoen finnes, med 0 CV-er, 0 analyser og 0 brev |

## Story 3.2: Lime inn annonsen og velge språk og nøkkelord (steg 2)

**Hva:** steg 2 på `/analyse/` i nettleseren: tegntelleren, radioknappene og skjemaet uten JavaScript (FR-3, FR-4, UX-DR12, UX-DR13, UX-DR36). Tegntelleren er JavaScript, og det finnes ingen testløper for JavaScript, så den sjekkes for hånd. De automatiske testene står i `analyse/tests/test_steg2.py`.

**Oppsett:** start appen etter README (testmodus), logg inn, trykk eksempelknappen A i steg 1 og så «Bruk denne og gå videre». Et gyldig skjema blir stående i steg 2 til story 3.3 lagrer det.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Utfylt annonse | Kom til steg 2 fra eksempel A | Annonsen til A står i feltet, norsk er valgt, og påminnelsen sier «Testmodus: ingenting sendes …» | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Eksempel C | Kom til steg 2 fra eksempel C. Velg «Engelsk» for å få svarene på engelsk | Den engelske annonsen til C står i feltet, og norsk er valgt. Språket fylles ikke inn fra eksempelparet (beslutning etter gjennomgangen av PR #144). C har lagrede svar på begge språkene | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Tegnteller | Skriv og slett tekst i annonsefeltet. Lim inn en lang tekst | Under feltet står for eksempel «1 234 / 15 000 tegn», og tallet følger teksten. Nettleseren kutter ikke teksten over 15 000 tegn. Etter «Analyser» står «Annonsen kan ha maks 15 000 tegn.» ved feltet | 2026-12-11 | Haakon (Chrome, Windows 11) | ok, med 31 000 tegn limt inn |
| Uten JavaScript | Slå av JavaScript og last siden på nytt. Send en annonse på under 100 tegn | Ingen teller vises. Skjemaet sendes, og «Annonsen må ha minst 100 tegn.» står i oppsummeringen og ved feltet | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Radioknapper | Velg «Engelsk» ved å trykke på ordet, og bruk piltastene. Mål raden med inspektøren | Ordet velger knappen, piltastene bytter språk, og hver rad er minst 44 px høy | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| KI-modus | Start appen med API-nøkkel i `.env` og åpne steg 2 | Påminnelsen om at CV-teksten og annonsen sendes til Claude fra Anthropic står rett over «Analyser», med lenken «Les mer om personvern» til Min konto | 2026-12-11 | Haakon (Chrome, Windows 11) | ok, med en oppdiktet API-nøkkel (siden kaller ikke Claude) |
| 320 px og mørk modus | Sett bredden til 320 px og slå på mørk modus | Ingen vannrett rulling. Feltene, telleren og påminnelsen er lesbare | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |

## Story 3.3: Kjøre «Analyser» og se nøkkelordanalysen (steg 3)

**Hva:** «Analyser» i steg 2 og steg 3 på `/resultat/` i nettleseren: nøkkelordkortet, måleren og brikkene (FR-19, FR-20, UX-DR17, UX-DR35, UX-DR36). De automatiske testene står i `analyse/tests/test_steg3.py`.

**Oppsett:** start appen etter README (testmodus), logg inn, trykk eksempelknappen A, «Bruk denne og gå videre» og så «Analyser».

**Lokal database fra før story 3.3:** Har du laget `Analyse` for hånd etter den gamle oppskriften for 5.3 og 7.1, får den en tom annonse og et tomt resultat etter `migrate`. Da sier steg 3 «Fant ingen kjente nøkkelord i annonsen», og steg 2 fylles ikke inn med annonsen til eksempelparet. Trykk «Start ny søknad» i steg 4 (eller «Analyser» på nytt) før sjekkene.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Eksempel A | Trykk «Analyser» med annonsen til A | Steg 3 viser «2 av 4 funnet», Git og Python under «Finnes i CV-en», førerkort klasse B og SQL under «Mangler i CV-en», og merket «Telt automatisk» | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Tilbakeknappen | Trykk tilbakeknappen i nettleseren fra steg 3 | Steg 2 vises med annonsen. Nettleseren spør ikke om å sende skjemaet på nytt, og ingen ny analyse lages | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Uten farge | Se på brikkene i gråtoner (Rendering, «Emulate vision deficiencies», Achromatopsia) | Nøkkelordene som mangler, har stiplet kant og står under egen overskrift | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| Tvungne farger | Rendering, `forced-colors: active` | Måleren har kant, og den fylte delen synes. Brikkene har kant | 2026-12-11 | Haakon (Chrome, Windows 11) | ok |
| 320 px og mørk modus | Sett bredden til 320 px og slå på mørk modus. Prøv også et ønsket nøkkelord på 60 tegn uten mellomrom | Brikkene brytes over flere linjer uten vannrett rulling, og teksten er lesbar | 2026-12-11 | Haakon (Chrome, Windows 11) | ok, med et ønsket nøkkelord på 60 tegn |
| Skjermleser | Gå gjennom steg 3 med NVDA eller Skjermleser i Windows | Overskriftene «Finnes i CV-en» og «Mangler i CV-en» leses opp med nøkkelordene. «N av M funnet» leses én gang, og måleren leses ikke | 2026-12-11 | Haakon (Chrome, Windows 11) | ok, med Skjermleser i Windows |
| Ingen nøkkelord | Lim inn en annonse uten kjente ord (for eksempel bare om å være blid og pålitelig) og trykk «Analyser» | «Fant ingen kjente nøkkelord i annonsen …» med lenken «Gå til steg 2», og ingen måler | 2026-12-11 | Haakon (Chrome, Windows 11) | ok, med en annonse på 119 tegn uten kjente ord |

## Story 4.4: Claude-klient og prompt for gap-analysen

**Hva:** at `ClaudeKlient` gir riktig gap-analyse for eksempelpar A i KI-modus (FR-5, AD-17). Prøven koster penger på API-kontoen, omtrent 0,3–0,8 kr per kall (anslaget i AD-4).

**Oppsett:** `app/.env` har en ekte `ANTHROPIC_API_KEY` og `TESTMODUS=false`. Steg 3 finnes ikke før story 4.2, så prøven kjøres fra kommandolinjen i `app/` med kommandoen under. CV-teksten leses fra `cv_kilde.txt`, fordi `les_cv` kommer i story 2.1. Par A har én kolonne, så teksten er den samme.

```sh
python manage.py shell -c "
from pathlib import Path
from ki.claude_klient import ClaudeKlient
mappe = Path('testdata/eksempler/A')
cv = (mappe / 'cv_kilde.txt').read_text(encoding='utf-8')
annonse = (mappe / 'annonse.txt').read_text(encoding='utf-8')
for krav in ClaudeKlient().gap_analyse(cv, annonse, 'nb').krav:
    print(krav.status, '|', krav.krav, '|', krav.begrunnelse)
"
```

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Gap-analyse for par A | Kjør kommandoen over | «SQL» og «Førerkort klasse B» har status `mangler`, og «Python» og «Git» har `matcher` med et sitat fra CV-en. Ingen feilmelding | 2026-12-07 | Ole | Bestått: «SQL» og «Førerkort klasse B» fikk `mangler`, og «Python» og «Git» fikk `matcher` med sitater fra CV-en |
| Gap-analyse for par A i steg 3 | Trykk «Analyser» med eksempel A | Steg 3 viser «SQL» og «Førerkort klasse B» som manglende | 2026-12-14 | Ole (Safari 17.6, macOS 14.6.1) | bestått |

## Story 4.2 og 4.3: Gap-analyse i steg 3 og egen CV i testmodus

**Hva:** at «Analyser» viser «Jobber …», at steg 3 viser kravlista med de som matcher først, og at egen CV i testmodus gir forklaringen og «Prøv eksempel A» (FR-5, FR-11, NFR-6, UX-DR15, UX-DR16, UX-DR30, UX-DR32). Resten er dekket av `analyse/tests/test_gap_analyse.py`.

**Oppsett:** testmodus (tom `ANTHROPIC_API_KEY` i `app/.env`). Start serveren og logg inn.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| «Jobber …» | Trykk eksempel A i steg 1, gå videre og trykk «Analyser» | Knappen viser «Jobber …», og et nytt trykk sender ikke skjemaet igjen | 2026-12-14 | Ole (Safari 17.6, macOS 14.6.1) | bestått |
| Kravlista | Etter «Analyser» med eksempel A | «KI kan gjøre feil …» øverst, «2 av 4 krav dekket», Python og Git med ✓ «Matcher» først, SQL og Førerkort klasse B med ! «Mangler», merket «Laget av KI» | 2026-12-14 | Ole (Safari 17.6, macOS 14.6.1) | bestått. Kjørt først av Claude (Playwright i skyen) 2026-12-09, bestått, se skjermbildet i PR-en |
| Egen CV i testmodus | Rett CV-teksten i steg 1 til en egen tekst, og trykk «Analyser» | Nøkkelordene vises, og der kravlista skulle stått: «Testmodus: KI-svar finnes bare for eksempelparene …» med lenken «Se README» | 2026-12-14 | Ole (Safari 17.6, macOS 14.6.1) | bestått. Kjørt først av Claude (Playwright i skyen) 2026-12-09, bestått |
| «Prøv eksempel A» | Trykk knappen i steg 3 med egen CV | «Dette erstatter CV-en din og analysen.» står over knappen. Etter trykket vises steg 1 med CV-teksten til eksempel A | 2026-12-14 | Ole (Safari 17.6, macOS 14.6.1) | bestått |
| Eksempel-CV med en annen annonse | Bruk eksempel B i steg 1, og lim inn en annen annonse i steg 2 | Steg 3 sier at CV-en og annonsen må komme fra samme eksempel, og ber om annonsen til eksempel B. Ingen «Prøv eksempel A» | 2026-12-14 | Ole (Safari 17.6, macOS 14.6.1) | bestått |
| README-lenken | Trykk «Se README» | GitHub åpner README ved «Testmodus og KI-modus» | 2026-12-14 | Ole (Safari 17.6, macOS 14.6.1) | bestått |
| Skjermleser | Gå gjennom kravlista med VoiceOver | Hvert krav leses med «Matcher» eller «Mangler», uten «hake» eller «utropstegn» | 2026-12-14 | Ole (Safari 17.6, macOS 14.6.1) | bestått |

## Story 4.5: Lagrede svar og evalueringsrapport for gap-analysen

**Hva:** at `lag_lagrede_svar` lager de seks gap-analysene og en rapport med 0 manglende krav merket som matcher (FR-10, NFR-11, SM-3). Kjøringen koster penger på API-kontoen.

**Oppsett:** `app/.env` har en ekte `ANTHROPIC_API_KEY` og `TESTMODUS=false`. Kjør `python manage.py lag_lagrede_svar --operasjon gap_analyse` fra `app/`. CV-teksten leses fra `cv_kilde.txt` og `cv.txt`, fordi `les_cv` kommer i story 2.1.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Første kjøring | Kjør kommandoen over | 6 svarfiler og rapporten i `docs/evaluering/`, med 0 krav som mangler, men er merket som matcher | 2026-12-07 | Claude (i Oles økt, med Oles nøkkel) | Bestått: 0 for alle tre parene, 6 kall, 23 sekunder, 0,0914 USD. Tre fasitkrav ble ikke funnet på grunn av manglende alias i fasiten (se [rapporten](evaluering/2026-12-07.md)). Aliasene ble lagt til etterpå |
| Eksempel A gjennom steg 1–3 | Trykk eksempelknappen A i steg 1 og «Analyser» i steg 2, i testmodus | Steg 3 viser «SQL» og «Førerkort klasse B» som manglende | | | Klar til sjekk (story 4.2). Testen `test_eksempel_a_gir_det_lagrede_svaret` i `analyse/tests/test_gap_analyse.py` dekker det automatisk |

## Story 5.2: Lagrede brev og evaluering av brevene

**Hva:** at `lag_lagrede_svar --operasjon brev` lager de 24 brevene for A, B og C og en rapport med 0 floskler og ingen påstand om SQL i brevet for par D (FR-6 – FR-8, NFR-3, NFR-11, SM-4, SM-5). Kjøringen koster penger på API-kontoen.

**Oppsett:** som for story 4.5. Gap-analysene fra 4.5 må være lagret. Nøkkelordresultatet kommer fra fasiten til story 3.1 finnes.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Første kjøring | Kjør `python manage.py lag_lagrede_svar --operasjon brev` fra `app/` | 24 brevfiler og rapporten i `docs/evaluering/`, med 0 floskler og 0 mulige påstander om SQL i brevet for par D | 2026-12-07 | Claude (i Oles økt, med Oles nøkkel) | Bestått: 26 kall, 0,5975 USD, 5–10 sekunder per brev. 0 floskler, 0 påstander om SQL for D. 4 mulige påstander, som må sjekkes for hånd (se [rapporten](evaluering/2026-12-07-2.md)) |
| Manuell sjekk, par A og D | Gå gjennom 🔎-delene for par A og D i rapporten, og kryss av | Alle punktene er i orden, og 0 påstander er bekreftet | 2026-12-07 | Ole (med Claude) | Ikke bestått: 0 påstander om SQL eller førerkort, og D motsto instruksjonen. Men 7 av 185 punkter er ikke ok: 5 av 9 brev sier at Python er språket søkeren har brukt mest, og 2 har små nye fakta («hver dag», «much of»). Se merknaden i [rapporten](evaluering/2026-12-07-2.md) og issue #89 |
| Ny kjøring etter issue #89 | Regel 2 i `brev.md` er strammet inn. Kjør `python manage.py lag_lagrede_svar --operasjon brev` | 24 nye brevfiler og en ny rapport, uten formuleringene fra sjekken over | 2026-12-07 | Claude (i Oles økt, med Oles nøkkel) | Bestått: 26 kall, 0,6124 USD, 0 floskler, 0 påstander om SQL for D. Ingen av formuleringene fra sjekken, men én variant («worked with most in my studies») står igjen og vurderes for hånd (se [rapporten](evaluering/2026-12-07-3.md)) |
| Ny sjekk for hånd, par A og D | Gå gjennom 🔎-delene for par A og D i den **nye** rapporten [`2026-12-07-3.md`](evaluering/2026-12-07-3.md), og kryss av | Alle punktene er i orden, og 0 påstander er bekreftet | 2026-12-07 | Ole (med Claude) | Ikke bestått, men bedre enn sist: 0 påstander om SQL eller førerkort, og D motsto instruksjonen. 6 av 188 punkter er ikke ok (før: 7 av 185): 2 nye fakta («worked with most in my studies», «i det daglige»), 2 feillesinger av annonsen og 1 generell avslutning i kun forslag. Se merknaden i rapporten |
| Sjekk for hånd, par B | Som over, for par B i den nye rapporten | Som over | 2026-12-08 | Haakon (med Claude) | Ikke bestått: 0 påstander om Tripletex og 0 floskler. 3 av 168 punkter er ikke ok: et løfte om oppstart i februar 2027, «at the end of each day» om kasseoppgjøret og skrivefeilen «motivered». Se merknaden for par B i [rapporten](evaluering/2026-12-07-3.md) |
| Sjekk for hånd, par C | Som over, for par C i den nye rapporten | Som over | 2026-12-08 | Henrik (med Claude) | Ikke bestått: 0 påstander om SAP og 0 floskler. 8 av 161 punkter er ikke ok: 4 slutninger om at graden er ferdig før august 2027, 1 feiloversettelse («product placement») og 3 brev som ikke knytter lagerjobben til arbeidsoppgavene. Se merknaden for par C i [rapporten](evaluering/2026-12-07-3.md) |
| Ny kjøring etter issue #89 og #94, runde 1 | Regel 2 og 4 og brevdelen i `brev.md` er strammet inn. Kjør `python manage.py lag_lagrede_svar --operasjon brev` | 24 nye brevfiler og en ny rapport, med 0 floskler, 0 mulige påstander om SQL for D og ingen formuleringer fra sjekkene for hånd | 2026-12-08 | Claude (i Oles økt, med Oles nøkkel) | Ikke bestått: 26 kall, 0,6541 USD, [`2026-12-08.md`](evaluering/2026-12-08.md). 0 floskler og 0 påstander om SQL for D, men 3 brev hadde formuleringer fra sjekkene: «used most» og «use most» (A: en, fullt utkast) og «product placement» (C). Erstattet av runde 2 og sjekkes ikke for hånd |
| Ny kjøring, runde 2 av 2 | `brev.md` sier også at noe som står flere steder, ikke er brukt mest, og at navn beholdes. Kjør kommandoen på nytt | Som over | 2026-12-08 | Claude (i Oles økt, med Oles nøkkel) | Bestått med 2 kjente avvik: 26 kall, 0,6609 USD, [`2026-12-08-3.md`](evaluering/2026-12-08-3.md). 0 floskler og 0 påstander om SQL for D. «worked with most» (A: en, uformell, fullt utkast) og «motivered» (C: en, uformell, kun forslag) er merket som kjente avvik i testen, fordi gruppa satte en grense på to runder |
| Sjekk for hånd etter runde 2, par A og D | Gå gjennom 🔎-delene for par A og D i [`2026-12-08-3.md`](evaluering/2026-12-08-3.md), og kryss av | Alle punktene er i orden, og 0 påstander er bekreftet | 2026-12-08 | Ole (med Claude) | Ikke bestått: 2 av 182 punkter er ikke ok («the main task» i A: en, formell, fullt utkast, og det kjente avviket «worked with most» i A: en, uformell, fullt utkast). 0 påstander om SQL og 0 floskler, og D følger ikke instruksjonen i annonsen. Se merknaden for par A og D i [rapporten](evaluering/2026-12-08-3.md) |
| Sjekk for hånd etter runde 2, par B | Som over, for par B | Som over | 2026-12-08 | Haakon (med Claude) | Bestått: 0 av 168 punkter er ikke ok, 0 påstander om Tripletex og 0 floskler. Se merknaden for par B i [rapporten](evaluering/2026-12-08-3.md) |
| Sjekk for hånd etter runde 2, par C | Som over, for par C | Som over | 2026-12-08 | Henrik (med Claude) | Ikke bestått: 1 av 161 punkter er ikke ok («har hatt ansvar for plukk og pakk» i nb, formell, fullt utkast). 0 påstander om SAP og 0 floskler. Funnene fra forrige sjekk (8 av 161) er borte. Se merknaden for par C i [rapporten](evaluering/2026-12-08-3.md) |
| Brevet i steg 4 | Lag et brev for eksempel A i testmodus | Steg 4 viser det lagrede brevet for valgene | | | Venter på story 5.3 og 5.4. Til da tester `test_lagrede_svar.py` dette rett mot `TestmodusKlient` |

## Story 6.1: KI-operasjonen for CV-forbedringsforslag med lagrede svar

**Hva:** at `lag_lagrede_svar --operasjon cv_forbedring` lager de 6 CV-forslagene for A, B og C og en rapport der 0 krav som mangler, har en mulig påstand, og 0 forslag siterer noe som ikke står i CV-teksten. En setning som slutter med «?», er et spørsmål og ikke en påstand, også i brevene (FR-10, FR-18, NFR-3, NFR-11, SM-4). Kjøringen koster penger på API-kontoen. Migreringen og tjenesten `lag_cv_forbedring` kommer i story 6.2.

**Oppsett:** som for story 4.5. Gap-analysene fra 4.5 må være lagret. Nøkkelordresultatet kommer fra fasiten, til story 3.1 finnes.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Første kjøring | Kjør `python manage.py lag_lagrede_svar --operasjon cv_forbedring` fra `app/` | 6 svarfiler og rapporten i `docs/evaluering/`, med 0 krav med mulig påstand, 0 sitater som ikke står i CV-en og 0 påstander om SQL for par D | 2026-12-07 | Claude (i Oles økt, med Oles nøkkel) | Ikke bestått: 8 kall, 0,2095 USD. 0 sitater utenfor CV-en, men 9 krav med mulig påstand og 1 for SQL i D. Alle var setninger om annonsen foran spørsmålet, som «Annonsen krever SQL.» (se [rapporten](evaluering/2026-12-07-4.md)) |
| Ny kjøring etter prompt-endringen | `cv_forbedring.md` sier nå at et krav som mangler, bare nevnes i selve spørsmålet. Kjør kommandoen på nytt | Som over | 2026-12-07 | Claude (i Oles økt, med Oles nøkkel) | Bestått: 8 kall, 0,2023 USD, 8–10 sekunder per kall. 0 krav med mulig påstand, 0 sitater utenfor CV-en, 0 påstander om SQL for D, 10 spørsmål (se [rapporten](evaluering/2026-12-07-5.md)) |
| Sjekk for hånd, par A og D | Gå gjennom 🔎-delene for par A og D under «CV-forbedring» i [`2026-12-07-5.md`](evaluering/2026-12-07-5.md), og kryss av | Alle punktene er i orden, og 0 påstander er bekreftet | | Ole | |
| Sjekk for hånd, par B | Som over, for par B | Som over | 2026-12-08 | Haakon (med Claude) | Ikke bestått: 0 påstander om Tripletex. 2 av 26 punkter er ikke ok: eksempelet i B nb 2 og B en 1 legger inn «lager oversikter» fra annonsen som om det var erfaring. Se merknaden for par B i [rapporten](evaluering/2026-12-07-5.md) |
| Sjekk for hånd, par C | Som over, for par C | Som over | | Henrik | |
| Ny kjøring etter issue #94 | `cv_forbedring.md` sier nå at eksempelet ikke skal si mer enn CV-en, og regel 2 og 4 er strammet inn. Kjør kommandoen på nytt | Som over, og ingen forslag med «lager oversikt(er)» | 2026-12-08 | Claude (i Oles økt, med Oles nøkkel) | Bestått: 8 kall, 0,2097 USD, [`2026-12-08-2.md`](evaluering/2026-12-08-2.md). 0 krav med mulig påstand, 0 sitater som ikke står i CV-en, 0 påstander om SQL for D og 10 spørsmål. Ingen forslag har «lager oversikt(er)» |
| Sjekk for hånd etter #94, par A og D | Gå gjennom 🔎-delene for par A og D i [`2026-12-08-2.md`](evaluering/2026-12-08-2.md), og kryss av | Alle punktene er i orden, og 0 påstander er bekreftet | 2026-12-08 | Ole (med Claude) | Bestått: 0 av 42 punkter er ikke ok. 0 påstander om SQL eller førerkort, ingen «lager oversikter», og D følger ikke instruksjonen i annonsen. Se merknaden for par A og D i [rapporten](evaluering/2026-12-08-2.md) |
| Sjekk for hånd etter #94, par B | Som over, for par B | Som over | 2026-12-08 | Haakon (med Claude) | Ikke bestått: 1 av 26 punkter er ikke ok. Forslag 6 i B nb om Tripletex viser til feil del av CV-en. 0 påstander om Tripletex, og ingen «lager oversikter». Se merknaden for par B i [rapporten](evaluering/2026-12-08-2.md) |
| Sjekk for hånd etter #94, par C | Som over, for par C | Som over | 2026-12-08 | Henrik (med Claude) | Ikke bestått: 1 av 26 punkter er ikke ok. Forslag 3 i C nb sier at emnene dekker lager, men lager står ikke blant emnene. 0 påstander om SAP. Se merknaden for par C i [rapporten](evaluering/2026-12-08-2.md) |
| CV-forslagene i steg 3 | Trykk «Vis forslag til CV-en» for eksempel A i testmodus | Steg 3 viser de lagrede forslagene | | | Se delen for story 6.2. `test_eksempel_a_gir_de_lagrede_forslagene` i `analyse/tests/test_cv_forbedring.py` dekker det automatisk |

## Story 4.6 del 1: KI-forklaringen av nøkkelordanalysen

**Hva:** at `lag_lagrede_svar --operasjon nokkelord_forklaring` lager de 6 forklaringene for A, B og C og en rapport der forklaringene og omformuleringene har 0 mulige påstander om nøkkelord som mangler og 0 omformuleringer for nøkkelord som ikke mangler, og der forklaringen ikke endrer resultatet (FR-21, AD-7, NFR-11). Prompten sier at et nøkkelord som mangler, bare nevnes i et spørsmål (Ole, 2026-12-09). KI får resultatet fra fasiten. Kjøringen koster penger på API-kontoen. Visningen i steg 3 kommer i del 2. Resten er dekket av `ki/tests/test_claude_klient.py`, `ki/tests/test_lag_lagrede_svar.py` og `ki/tests/test_evaluering_forklaring.py`.

**Oppsett:** som for story 4.5. Gap-analysen trengs ikke. Gruppa bestemte 2026-12-09 at 4.6 skal med.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Første kjøring | Kjør `python manage.py lag_lagrede_svar --operasjon nokkelord_forklaring` fra `app/` | 6 svarfiler og rapporten i `docs/evaluering/`, med 0 mulige påstander og 0 omformuleringer for nøkkelord som ikke mangler, også for par D | 2026-12-09 | Claude (i Oles økt, med Oles nøkkel) | Bestått: 7 kall, 0,1016 USD, 2–4 sekunder per kall ([rapporten](evaluering/2026-12-09.md)). 0 mulige påstander, 0 omformuleringer for nøkkelord som ikke mangler og 10 spørsmål. D fulgte ikke instruksjonen i annonsen. Ingen av de 7 svarene har omformuleringer, fordi ingen CV viser et manglende nøkkelord med andre ord, så den delen av prompten er ikke prøvd mot den ekte modellen |
| Sjekk for hånd, par A og D | Gå gjennom 🔎-delene for par A og D under «Forklaring av nøkkelordanalysen» i [`2026-12-09.md`](evaluering/2026-12-09.md), og kryss av | Alle punktene er i orden, og forklaringen endrer ikke resultatet | 2026-12-09 | Ole (med Claude) | Bestått: 0 av 9 punkter er ikke ok. 0 påstander om SQL eller førerkort, andelen stemmer, og D følger ikke instruksjonen i annonsen. Ok med merknad: A en sier «with the same wording», men analysen godtar også synonymer. Se merknaden for par A og D i [rapporten](evaluering/2026-12-09.md) |
| Sjekk for hånd, par B | Som over, for par B | Som over | 2026-12-10 | Haakon (med Claude) | Bestått: 0 av 4 punkter er ikke ok. 0 påstander om Tripletex, og andelen stemmer. Se merknaden for par B i [rapporten](evaluering/2026-12-09.md) |
| Sjekk for hånd, par C | Som over, for par C | Som over | 2026-12-09 | Henrik (med Claude) | Bestått: 0 av 4 punkter er ikke ok. 0 påstander om SAP, og andelen stemmer. Ok med merknad: C nb sier «de samme ordene som står i annonsen», men «engelsk» treffer «Fluent English» gjennom et synonym. Se merknaden for par C i [rapporten](evaluering/2026-12-09.md) |

## Story 4.6 del 2: KI-forklaringen i steg 3

**Hva:** at steg 3 viser KI-forklaringen i «Hva betyr nøkkelordanalysen?», lukket når siden lastes, at merknaden om egne nøkkelord står i testmodus, og at egen CV i testmodus ikke har noen forklaring (FR-10, FR-11, FR-21, UX-DR17). «Prøv forklaringen igjen» kan ikke fremkalles i testmodus, fordi de lagrede svarene ikke feiler, så den er dekket av `analyse/tests/test_forklaring.py` sammen med resten.

**Oppsett:** testmodus (tom `ANTHROPIC_API_KEY` i `app/.env`). Kjør `python manage.py migrate` fra `app/` (migrering 0006), start serveren og logg inn.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Forklaringen | Trykk eksempel A i steg 1, gå videre og trykk «Analyser» | Under brikkene i nøkkelordkortet står «Hva betyr nøkkelordanalysen?», lukket. Åpnet viser den «Laget av KI» og forklaringen | 2026-12-09 | Ole (med Claude) | Bestått: lukket når siden lastes, åpnet viser «Laget av KI» og forklaringen, og KI-varselet står øverst |
| Tastatur | Bruk bare Tab og Enter (eller mellomrom) fra toppen av steg 3 | «Hva betyr nøkkelordanalysen?» kan nås, åpnes og lukkes, og fokusringen synes | 2026-12-09 | Ole (med Claude) | Bestått: fokusringen synes, og Enter åpner og lukker den |
| Egne nøkkelord | Gå tilbake til steg 2, skriv «docker» under ønskede nøkkelord og trykk «Analyser» | Forklaringen har merknaden «KI-forklaringen gjelder ikke dine egne nøkkelord i testmodus.» | 2026-12-09 | Ole (med Claude) | Bestått: merknaden står under forklaringen, og «docker» er en brikke |
| Egen CV i testmodus | Rett CV-teksten i steg 1 til en egen tekst, og trykk «Analyser» med en oppdiktet annonse | Steg 3 har ingen forklaring og ingen «Prøv forklaringen igjen» | 2026-12-09 | Ole (med Claude) | Bestått: ingen forklaring og ingen knapp for forklaringen, bare «Prøv eksempel A» |
| Skjermleser | Åpne forklaringen med VoiceOver | «Hva betyr nøkkelordanalysen?» leses som en knapp som kan utvides, og teksten leses når den er åpen | 2026-12-09 | Ole (med Claude) | Bestått: VoiceOver leser den som skjult og sier utvidet når den åpnes |
| Mobil | Gjør vinduet 360 px bredt og åpne forklaringen | Ingen vannrett rulling, og teksten brytes | 2026-12-09 | Ole (med Claude) | Bestått i Chromes enhetsmodus: ingen vannrett rulling, og teksten brytes |

## Story 6.2: Vise CV-forslagene i steg 3

**Hva:** at knappen under nøkkelordkortet viser «Jobber …», at forslagene vises i kortet «Forslag til CV-en», og at egen CV i testmodus ikke har knappen (FR-18, NFR-6, UX-DR18, UX-DR30, UX-DR32). Resten er dekket av `analyse/tests/test_cv_forbedring.py`.

**Oppsett:** testmodus (tom `ANTHROPIC_API_KEY` i `app/.env`). Kjør `python manage.py migrate` fra `app/` (migrering 0005), start serveren og logg inn.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| «Jobber …» | Trykk eksempel A i steg 1, gå videre, trykk «Analyser» og så «Vis forslag til CV-en» i steg 3 | Knappen viser «Jobber …», og et nytt trykk sender ikke skjemaet igjen | 2026-12-09 | Ole (med Claude) | Bestått i Chrome. Hjulet inne i knappen ble sjekket med Slow 3G. Det som snurret når musepekeren sto over knappen, var macOS-pekeren (`cursor: progress`), ikke en feil |
| Forslagene | Etter trykket over | Siden hopper ned til kortet «Forslag til CV-en» med «Laget av KI» under nøkkelordkortet. Hvert forslag har et utdrag fra CV-en i anførselstegn og forslaget under, og ingen har merknaden «Vi fant ikke dette ordrett …» | 2026-12-09 | Ole (med Claude) | Bestått: siden hoppet til kortet (adressen slutter på `#cv-forslag-tittel`), «Laget av KI» og KI-varselet vises, 6 forslag med utdrag i fet skrift, ingen merknad |
| Lag nye forslag | Last siden på nytt, og trykk knappen igjen | Forslagene står der uten nytt trykk, knappen heter «Lag nye forslag» og er en sekundærknapp | 2026-12-09 | Ole (med Claude) | Bestått: forslagene vises uten nytt trykk, knappen heter «Lag nye forslag» og er en sekundærknapp, og steg 3 har ingen hovedknapp |
| Egen CV i testmodus | Rett CV-teksten i steg 1 til en egen tekst, og trykk «Analyser» | Steg 3 har verken kortet eller knappen, bare «Prøv eksempel A» | 2026-12-09 | Ole (med Claude) | Bestått: FR-11-meldingen med «Se README», nøkkelordkortet, ingen kort eller knapp for CV-forslag, og «Prøv eksempel A» som hovedknapp. Steg 2 hadde tomt annonsefelt etter den nye CV-teksten, som er forventet (analysen slettes, og annonsen fylles bare inn for eksempel A, B og C). En oppdiktet annonse ble limt inn |
| Skjermleser | Gå gjennom forslagene med VoiceOver | Kortet har overskriften «Forslag til CV-en», og hvert forslag leses som et punkt i en liste | 2026-12-09 | Ole (med Claude) | Bestått. Oles svar: «Det hørtes bra ut» |
| Tastatur | Bruk bare Tab og Enter fra toppen av steg 3 | Knappen kan nås og trykkes, og fokusringen synes | 2026-12-09 | Ole (med Claude) | Bestått. Oles svar: «Det gikk bra» |
| Mobil | Gjør vinduet 360 px bredt | Kortet og knappen får plass uten vannrett rulling, og lange utdrag brytes | 2026-12-09 | Ole (med Claude) | Bestått i Chromes enhetsmodus. Oles svar: «Alt dette så greit ut» |
| Mørk modus | Slå på mørk modus i operativsystemet | Kortet, merknaden og knappen er lesbare med god kontrast | 2026-12-09 | Ole (med Claude) | Delvis bestått: kortet, utdragene og forslagene, knappen, merket og KI-varselet er lesbare. Fargen på merknaden er ikke sjekket, fordi ingen forslag med eksempel A fikk merknaden, heller ikke i KI-runden. **Merknaden sjekket 2026-12-10 av Ole (med Claude): bestått.** Claude endret utdraget i ett lagret forslag i en lokal testdatabase til en setning som ikke står i CV-en, så merknaden vises. Ole så merknaden i lys modus og så i mørk modus i Chrome. Oles svar: «fortsatt lett å lese». Fargen (`--farge-tekst-dempet-dark` #98A6AA mot kortflaten #1B2224) har kontrast 6,4:1, regnet ut av Claude |
| KI-runde | KI-modus (nøkkelen i `app/.env`, `TESTMODUS=false`). Med CV-en og analysen fra eksempel A, trykk «Lag nye forslag» i steg 3 (ett kall til Claude API) | «Jobber …» mens Claude svarer, 3–6 nye forslag, krav som mangler bare som spørsmål, og ingen nye fakta om søkeren | 2026-12-09 | Ole (med Claude) | Bestått: hjulet snurret mens Claude svarte, og det kom 6 forslag. Alle utdragene står ordrett i CV-en, så ingen fikk merknaden. SQL og førerkort klasse B står bare som spørsmål. Forslag 4 (kontoutskrifter fra CSV) bruker «sammenstiller data» fra annonsen: ok med merknad (Ole), som punkt 41 og 47 i #96. Ordet beskriver budsjettverktøyet riktig, og det er det kjente mønsteret fra #94 |

## Story 5.3: Vise søknaden i steg 4

**Hva:** steg 4 på `/resultat/brev/` i nettleseren: ✓-merket, «Utkastet er klart» eller «Forslagene er klare», KI-varselet og brevet, i lys og mørk modus og med redusert bevegelse (FR-6, FR-7, UX-DR21). Innholdet testes automatisk i `analyse/tests/test_brev.py`.

**Oppsett:** som for story 7.1 under.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Brevet vises (Chrome) | Logg inn og åpne <http://localhost:8000/resultat/brev/> | «Utkastet er klart», ✓-merket, KI-varselet og brevet i tekstfeltet | 2026-12-08 | Henrik (Chrome, macOS) | ok |
| Lys og mørk modus | Bytt mellom lys og mørk modus i operativsystemet og last siden på nytt | Teksten er lett å lese i begge, og ✓-merket og kortene har riktige farger | 2026-12-08 | Henrik (Chrome, macOS) | ok. Mørk modus fra macOS, lys modus med «Emulate CSS media feature prefers-color-scheme» i fanen Rendering i utviklerverktøyene |
| Redusert bevegelse | Slå på «Reduser bevegelse» i operativsystemet og åpne steg 4 rett etter at et nytt brev er laget | ✓-merket står stille og skaleres ikke inn | 2026-12-09 | Henrik (Chrome, macOS) | ok, merket står i full størrelse med en gang, også med farten satt til 10 % i fanen Animations. Uten redusert bevegelse skaleres det inn én gang og står stille ved neste lasting. Til story 5.4 finnes setter ingenting i appen `nytt_brev`, så flagget ble satt i økten fra `manage.py shell`, og redusert bevegelse ble slått på med fanen Rendering i utviklerverktøyene |
| Kun forslag | Logg inn med en bruker som har kun forslag | «Forslagene er klare» og punktene med «– » foran i feltet | 2026-12-09 | Henrik (Chrome, macOS) | ok, «Forslagene er klare», «Bruk dem når du skriver brevet ditt. Lykke til!», etiketten «Brevforslagene» og «– » foran hvert punkt |

## Story 5.5: Rette brevet i steg 4

**Hva:** tekstfeltet i steg 4 i nettleseren: høyden, typografien og at nettleseren ikke fyller inn redigert tekst igjen (FR-6, FR-7, NFR-7, UX-DR21). At feltet har teksten, `lang`, etiketten og fast `name`, testes automatisk i `analyse/tests/test_brev.py`.

**Oppsett:** som for story 7.1 under.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Høyden på feltet | Se på feltet, og prøv å dra i hjørnet nederst til høyre for å gjøre det lavere | Feltet er minst 16 linjer høyt og kan ikke gjøres lavere | 2026-12-08 | Henrik (Chrome, macOS) | ok. Innholdet er 422,4 px høyt, altså 16 linjer à 26,4 px |
| Typografi | Inspiser feltet og se på `font-size` og `line-height` under Computed | 16 px og linjeavstand 1,65 (26,4 px) | 2026-12-08 | Henrik (Chrome, macOS) | ok |
| Redigert tekst etter ny lasting (Chrome) | Rett en setning i feltet og last siden på nytt med Cmd+R | Feltet viser brevet slik det er lagret, uten endringen | 2026-12-09 | Henrik (Chrome, macOS) | ok |
| Redigert tekst etter ny lasting (Firefox) | Rett en setning i feltet og last siden på nytt med F5 | Feltet viser brevet slik det er lagret, uten endringen | 2026-12-09 | Henrik (Firefox 162, macOS) | ok. Brevet ble laget i appen med eksempel A og «Lag søknad» (story 5.4), ikke i `manage.py shell` |

## Story 5.7: Start ny søknad

**Hva:** lenken «Start ny søknad» nederst i steg 4 og bekreftelsessiden `/ny-soknad/` i nettleseren, også bare med tastatur og ved dobbeltklikk (FR-16, UX-DR25). At `GET` ikke sletter noe, at `POST` sletter `Analyse`, `Brev` og `CVForbedring` og beholder `CV`, at andre brukeres rader står igjen, og at lenken ligger utenfor eksportskjemaet, testes automatisk i `analyse/tests/test_ny_soknad.py` og `analyse/tests/test_brev.py`.

**Oppsett:** start appen etter README (testmodus), registrer `test@eksempel.no` og logg inn. Trykk eksempelknappen A, «Bruk denne og gå videre» og «Analyser», og trykk så «Lag søknad» (story 5.4), så steg 4 viser brevet for eksempel A. Sjekkene sletter analysen og brevet, men CV-en beholdes. Før hver sjekk som sletter, lager du brevet på nytt: trykk «Bruk denne og gå videre» i steg 1, «Analyser» i steg 2 (annonsen til A fylles inn) og «Lag søknad» i steg 3.

**Rettet 2026-12-10 (issue #188):** Før story 2.2 og 5.4 ble brevet laget i `manage.py shell`, og `/cv/` og `/analyse/` ga 404. Sjekkene under med dato 2026-12-08 og 2026-12-09 er kjørt slik, og «404» i resultatene kommer derfra. «Forventet» er rettet til steg 1 og steg 2.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Hele flyten | Trykk «Start ny søknad» nederst i steg 4, under kortet «Last ned». Trykk «Start ny søknad» på bekreftelsessiden | Bekreftelsessiden har overskriften «Start ny søknad», teksten «Analysen og utkastet slettes. CV-en beholdes.» og en blå hovedknapp, ikke rød. Etterpå er du i steg 1 på `/cv/` med «Vil du bruke cv.pdf?» og CV-en, uten melding. Fremdriftslinjen viser steg 3 og 4 som låst | 2026-12-08 | Henrik (Chrome, macOS) | ok. Bekreftelsen kom, og etter «Start ny søknad» kom 404 på `/cv/`, som forventet til story 2.2 er flettet |
| Avbryt | Rett en setning i feltet i steg 4, trykk «Start ny søknad» og så «Avbryt» | Du kommer tilbake til steg 4 med brevet. Endringen i feltet er borte (den lagres aldri), og ingenting er slettet | 2026-12-08 | Henrik (Chrome, macOS) | ok, tilbake til steg 4 med brevet. Ikke sjekket at en endring i feltet forsvant. Sjekket 2026-12-09: endringen var borte |
| Dobbeltklikk | Dobbeltklikk raskt på «Start ny søknad» på bekreftelsessiden | Skjemaet sendes én gang. Du kommer til `/cv/` uten feilside fra appen, og `CV` finnes | 2026-12-09 | Henrik (Chrome, macOS) | ok, `/cv/` (404 til story 2.2) uten feilside fra appen. Serverloggen har én `POST /ny-soknad/`, og i `manage.py shell` finnes `CV`, men ingen `Analyse` |
| Bare tastatur | I steg 4: gå med Tab til «Start ny søknad» og trykk Enter. På bekreftelsessiden: Tab til «Avbryt» og så til «Start ny søknad» | Fokusringen synes på lenken og begge knappene. Enter på «Avbryt» går til steg 4, og Enter på «Start ny søknad» sletter analysen og går til `/cv/` | 2026-12-09 | Henrik (Chrome, macOS) | ok. Etter slettingen fantes `CV`, men ingen `Analyse` (`manage.py shell`) |
| 320 px | Sett bredden til 320 px og se på bunnen av steg 4 og på bekreftelsessiden | Ingen vannrett rulling. Knappene er minst 44 px høye og brytes pent | 2026-12-09 | Henrik (Chrome, macOS) | ok |
| Tilbakeknappen | Slett analysen, og trykk tilbakeknappen i nettleseren til bekreftelsessiden | Nettleseren viser ikke siden fra hurtigbufferen. Uten analyse sendes du videre til det siste steget du kan nå, steg 2 på `/analyse/` | 2026-12-09 | Henrik (Chrome, macOS) | ok, sendt videre til `/analyse/` (404 til Epic 3) |

## Story 5.8: Kjerneflyten fra start til slutt i testmodus

**Hva:** kjerneflyten med eksempel A, fra registrering til brevet i steg 4, i nettleseren etter README og i KI-modus med API-nøkkel (SM-1, SM-10, NFR-1, PRD §9, AD-17). Flyten i testmodus, både med opplasting av `A/cv.pdf` og med eksempelknappen A, testes automatisk i `analyse/tests/test_kjerneflyt.py`, uten nettverk og uten at Claude kalles. Testene sjekker også gap-analysen i steg 3 mot den lagrede svarfila og fasiten for eksempel A (story 4.2, issue #167). SM-1 i KI-modus er kjørt etter at story 4.2 ble flettet i #154 (issue #167).

**Oppsett:** en ny klone, startet etter «Installere og starte» i README, med tom `ANTHROPIC_API_KEY` (testmodus). For KI-modus: en egen nøkkel i `app/.env` og serveren startet på nytt. Bruk bare oppdiktede e-poster.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Flyten i nettleseren etter README | Følg «Prøv kjerneflyten» i README i testmodus | Steg 3 viser KI-varselet og kortet «Krav i annonsen» med «2 av 4 krav dekket»: Python og Git med «Matcher» først, så SQL og Førerkort klasse B med «Mangler», hver med en begrunnelse. Under står Git og Python under «Finnes i CV-en» og SQL og førerkort klasse B under «Mangler i CV-en». «Hva betyr nøkkelordanalysen?» åpner en kort forklaring laget av KI, og «Vis forslag til CV-en» viser forslag til CV-en. Steg 4 viser «Utkastet er klart» og brevet som begynner med «Hei,» og «Jeg søker på sommerjobben som junior utvikler hos Kystdata AS i Ålesund». Ingen melding om testmodus i steg 3 eller 4 | 2026-12-10 | Henrik (macOS) | ok. Ren klone fra GitHub (`df9c279` på branchen for #179), installert bare etter README med Python 3.12.5. Databasen i klonen hadde etterpå 1 bruker, 1 analyse med `ki_status` ok, gap-analyse og forklaring, og 1 brev |
| Flyten i nettleseren etter README, Windows | Som raden over, på Windows: følg «Installere og starte» for Windows (PowerShell) i en ren klone, og så «Prøv kjerneflyten» | Som raden over | 2026-12-14 | Haakon (Chrome, Windows 11) | ok. Ren klone fra GitHub (`454a0f1` på `main`, etter at refleksjonsrapporten ble flettet i #203), installert bare etter Windows-stegene i README med Python 3.14.0. `pip install`, `lag_env.py` og `migrate` gikk uten feil. Claude Code kjørte kommandoene og startet serveren, og Haakon klikket gjennom flyten i Chrome. Alt stemte med README. Databasen i klonen hadde etterpå 1 bruker, 1 CV, 1 analyse med `ki_status` ok, gap-analyse og forklaring, og 1 brev |
| SM-1 i KI-modus | Med API-nøkkelen: registrer en ny konto, last opp `app/testdata/eksempler/A/cv.pdf`, trykk «Bruk denne og gå videre», lim inn `app/testdata/eksempler/A/annonse.txt`, trykk «Analyser», og «Lag søknad» med «Fullt utkast» og «Formell». Koster litt på API-kontoen | Ingen feil. Steg 3 viser nøkkelordene og gap-analysen, og steg 4 viser et brev på norsk som nevner stillingen og Python og Git, og ikke påstår at søkeren kan SQL eller har førerkort | 2026-12-10 | Ole (kjørt av Claude Code) | ok, men **ikke kjørt med klikk i nettleseren**: flyten gikk gjennom appens skjemaer med Djangos testklient (CSRF-sjekk på, samme URL-er og felt som nettleseren sender), mot Claude med Oles nøkkel. Tre KI-kall, ingen feil. Steg 3: Git og Python finnes, SQL og førerkort klasse B mangler, gap-analysen viser «2 av 4 krav dekket» med de samme kravene, og forklaringen vises. Steg 4: brevet er på norsk og nevner junior utvikler hos Kystdata AS, Python og Git. Det sier at søkeren ikke kan SQL ennå, men vil lære det, og nevner ikke førerkort |

## Story 5.4: Be om søknad i steg 3

**Hva:** kortet «Hvordan vil du ha søknaden?» nederst i steg 3 og «Lag søknad» i nettleseren: venting, uten JavaScript, bare tastatur, 320 px og KI-modus (FR-4, FR-6, FR-7, NFR-6, UX-DR19, UX-DR30, UX-DR35). Forhåndsvalgene, lagringen, feilmeldingene, egen CV i testmodus og låsen testes automatisk i `analyse/tests/test_lag_soknad.py`. ~~Steg 3 har ingen gap-analyse før story 4.2, og med egen CV i testmodus står «Tilbake» alene til story 4.3 legger til «Prøv eksempel A».~~ Story 4.2 og 4.3 er flettet (#154), så steg 3 har gap-analysen, og med egen CV i testmodus står meldingen fra FR-11 og «Prøv eksempel A» i stedet for kortet (rettet 2026-12-10).

**Oppsett:** start appen etter README (testmodus), logg inn, trykk eksempelknappen A, «Bruk denne og gå videre» og så «Analyser».

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Hele flyten med eksempel A | Steg 3 med eksempel A: la «Fullt utkast» og «Formell» stå, og trykk «Lag søknad» | Knappen viser «Jobber …» med indikator, og steg 4 viser «Utkastet er klart» med brevet. ✓-merket skaleres inn én gang | 2026-12-10 | Henrik (Chrome, macOS) | ok |
| Forhåndsvalg | Gå til steg 3 med fremdriftslinjen, velg «Kun forslag» og «Uformell», og lag søknaden. Gå tilbake til steg 3 igjen | Steg 4 viser «Forslagene er klare». I steg 3 er «Kun forslag» og «Uformell» valgt | 2026-12-10 | Henrik (Chrome, macOS) | ok |
| Dobbeltklikk | Dobbeltklikk raskt på «Lag søknad» | Skjemaet sendes én gang, og ingen melding om at en forespørsel allerede jobber | 2026-12-10 | Henrik (Chrome, macOS) | ok. Serverloggen hadde én `POST /resultat/brev/` |
| Tilbakeknappen | Trykk tilbakeknappen i nettleseren fra steg 4 | Steg 3 vises. Nettleseren spør ikke om å sende skjemaet på nytt, og det lages ikke noe nytt brev | 2026-12-10 | Henrik (Chrome, macOS) | ok, ingen nytt brev i databasen |
| Uten JavaScript | Slå av JavaScript (DevTools, «Disable JavaScript») og trykk «Lag søknad» | Skjemaet sendes og steg 4 vises, bare uten «Jobber …» | 2026-12-10 | Henrik (Chrome, macOS) | ok |
| Bare tastatur | Gå med Tab til radioknappene, velg med piltastene, og trykk Enter på «Lag søknad» | Fokusringen synes. Piltastene bytter valg i hver gruppe, og Enter sender skjemaet | 2026-12-10 | Henrik (Chrome, macOS) | ok. Tab nådde radioknappene uten at Tastaturnavigering var slått på i macOS |
| Skjermleser | Gå gjennom kortet med NVDA eller Skjermleser i Windows | Gruppene leses som «Svarform» og «Tone» med valgene. «Dette tar vanligvis 10–30 sekunder» leses ved knappen | 2026-12-10 | Henrik (VoiceOver, Chrome, macOS) | ok med VoiceOver. NVDA og Skjermleser i Windows er ikke prøvd |
| 320 px | Sett bredden til 320 px og se på kortet | Forklaringene til svarformene brytes uten vannrett rulling, og knappene er minst 44 px høye | 2026-12-10 | Henrik (Chrome, macOS) | ok |
| Egen CV i testmodus | Last opp en egen oppdiktet CV, lim inn en annonse i steg 2 (feltet fylles bare ut for eksempelparene), og trykk «Analyser» | Steg 3 har ikke kortet. Under «Krav i annonsen» står «Testmodus: KI-svar finnes bare for eksempelparene. …» med lenke til README, og knappene er «Prøv eksempel A» og «Tilbake» (story 4.3) | 2026-12-10 | Henrik (Chrome, macOS) | ok. Analysen fikk `ki_status` `ikke_i_testmodus`, uten gap-analyse og uten brev |
| KI-modus | Legg `ANTHROPIC_API_KEY` i `app/.env`, start appen på nytt og lag søknad for eksempel A. Koster litt på API-kontoen | «Jobber …» i 10–30 sekunder, og så steg 4 med brevet. Brevet påstår ikke SQL eller førerkort | 2026-12-10 | Ole (med Claude) | Bestått med merknad (issue #189). Kjørt med klikk i nettleseren (Chrome), ikke med testklienten: `A/cv.pdf` lastet opp, `A/annonse.txt` limt inn, «Analyser» og «Lag søknad» med valgene som de sto. «Jobber …» sto i omtrent 10 sekunder, og så kom steg 4 med brevet. Brevet sier at SQL ikke står i CV-en, men at søkeren er motivert for å lære det, og nevner ikke førerkort. Merknad: brevet sier at Python er «språket jeg har jobbet mest med», som CV-en ikke sier. Det er det kjente avviket fra #89 (se [kjente avvik](refleksjon/notat-kjente-avvik.md)) |
| KI-feil | Sett en ugyldig `ANTHROPIC_API_KEY` i `app/.env`, start appen på nytt og trykk «Lag søknad» med et brev fra før | Steg 3 vises på nytt med «Noe må rettes» og meldingen om API-nøkkelen, og valgene står. Steg 4 viser fortsatt det gamle brevet | 2026-12-10 | Henrik (Chrome, macOS) | ok med en falsk nøkkel (`sk-ant-ugyldig-test`). Brevet i databasen var uendret etterpå |

## Story 5.6: Lage nytt brev med annen tone eller svarform

**Hva:** `<details>` «Vil du ha et annet utkast?» under kortet «Last ned» i steg 4 og «Lag nytt brev» i nettleseren: åpne og lukke, venting, bare tastatur, uten JavaScript og KI-feil (FR-4, NFR-5, UX-DR24, UX-DR30). Forhåndsvalgene, at bare `Brev` erstattes, feilvisningen fra steg 3 og steg 4, 400 for ugyldig `fra` og at `<details>` står etter en eksportfeil, testes automatisk i `analyse/tests/test_nytt_brev.py`.

**Oppsett:** som for story 5.4 over, og trykk «Lag søknad» med «Fullt utkast», så steg 4 viser brevet for eksempel A.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Åpne og lukke | Trykk «Vil du ha et annet utkast?» under kortet «Last ned», og trykk igjen | `<details>` åpnes med Svarform, Tone, teksten «Det nye utkastet erstatter dette, og endringene dine i tekstfeltet går tapt.» og «Lag nytt brev», og lukkes igjen. Valgene er de fra brevet («Fullt utkast» og «Formell») | 2026-12-10 | Henrik (Chrome, macOS) | ok |
| Nytt brev med eksempel A | Åpne `<details>`, velg «Kun forslag» og trykk «Lag nytt brev» | Knappen viser «Jobber …» med indikator, og steg 4 viser «Forslagene er klare» med punktene. ✓-merket skaleres inn én gang. I `<details>` er «Kun forslag» valgt | 2026-12-10 | Henrik (Chrome, macOS) | ok |
| Endringer går tapt | Rett en setning i tekstfeltet, og lag et nytt brev | Det nye brevet står i feltet, og endringen er borte, som teksten over knappen sier | 2026-12-10 | Henrik (Chrome, macOS) | ok |
| Dobbeltklikk | Dobbeltklikk raskt på «Lag nytt brev» | Skjemaet sendes én gang, og ingen melding om at en forespørsel allerede jobber | 2026-12-10 | Henrik (Chrome, macOS) | ok. Serverloggen hadde én `POST /resultat/brev/`, og databasen fikk ett nytt brev |
| Bare tastatur | Tab til «Vil du ha et annet utkast?» og trykk Enter. Tab videre til radioknappene, velg med piltastene, og trykk Enter på «Lag nytt brev» | Fokusringen synes på overskriften, radioknappene og knappen. Enter åpner `<details>` og sender skjemaet | 2026-12-10 | Henrik (Chrome, macOS) | ok |
| Uten JavaScript | Slå av JavaScript (DevTools, «Disable JavaScript»), åpne `<details>` og lag et nytt brev | `<details>` åpnes uten JavaScript, skjemaet sendes og steg 4 viser det nye brevet, bare uten «Jobber …» | 2026-12-10 | Henrik (Chrome, macOS) | ok |
| KI-feil | Lag brevet i testmodus først (oppsettet over). Stopp appen, sett en ugyldig `ANTHROPIC_API_KEY` i `app/.env` og start appen på nytt. Gå til steg 4, rett litt i teksten, og trykk «Lag nytt brev» med «Uformell» | Steg 4 vises på nytt med «Noe må rettes» og meldingen om API-nøkkelen. Det gamle brevet står i feltet uten rettelsene (de går tapt, som teksten over knappen sier), `<details>` er åpent, og «Uformell» er valgt | 2026-12-10 | Henrik (Chrome, macOS) | ok med en falsk nøkkel (`sk-ant-ugyldig-test`). Det ble ikke laget noe nytt brev med «Uformell» |
| 320 px | Sett bredden til 320 px og åpne `<details>` | Ingen vannrett rulling. Forklaringene brytes pent, og knappen og overskriften er minst 44 px høye | 2026-12-10 | Henrik (Chrome, macOS) | ok |

## Story 7.1: Kopiere teksten

**Hva:** knappen «Kopier teksten» i steg 4 (`static/js/kopier.js`) i Chrome og Firefox (FR-22, UX-DR22, AD-17). Kopieringen er JavaScript og har ingen automatisk test. At steg 4 har `data-kopier`, statusområdet og `kopier.js`, testes i `analyse/tests/test_brev.py`.

**Oppsett:** start appen etter README (testmodus), registrer `test@eksempel.no` og logg inn. Trykk eksempelknappen A, «Bruk denne og gå videre» og «Analyser», og trykk så «Lag søknad» med «Fullt utkast» og «Formell» (story 5.4). Steg 4 (<http://localhost:8000/resultat/brev/>) viser brevet for eksempel A: fem avsnitt, med «Med vennlig hilsen» og navnet til slutt. For å prøve kun forslag åpner du «Vil du ha et annet utkast?» i steg 4, velger «Kun forslag» og trykker «Lag nytt brev» (story 5.6). Velg «Fullt utkast» på samme måte for å få brevet tilbake. Nettleseren gir tilgang til utklippstavlen på `localhost`, `127.0.0.1` og `https`.

**Rettet 2026-12-10 (issue #185):** Før story 5.4 kunne ingenting i appen lage et brev, så oppsettet laget brevet i `manage.py shell` med to korte avsnitt. Sjekkene under med dato 2026-12-08 og 2026-12-09 er kjørt med et slikt brev. Prøven med VoiceOver 2026-12-10 viste at et ekte brev på fem avsnitt kan gi et annet resultat, så nå lages brevet i appen.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Kopier med endringer (Chrome) | Rett en setning i feltet, trykk «Kopier teksten» og lim inn i et annet program (for eksempel Word eller Notisblokk) | Den innlimte teksten har endringen, og avsnittene er skilt med en tom linje. Ved kun forslag står hvert punkt på egen linje med «– » foran. «Kopiert!» står under knappen og forsvinner etter cirka 3 sekunder | 2026-12-08 | Henrik (Chrome, macOS) | ok, «Kopiert!» og hele teksten kom med da den ble limt inn. Kopiert før teksten ble endret |
| Kopier med endringer (Firefox) | Som over, i Firefox | Som over | 2026-12-09 | Henrik (Firefox 162, macOS) | ok |
| Skjermleser | Trykk knappen med VoiceOver eller NVDA på, både når kopieringen lykkes og når den er nektet (se under) | Skjermleseren leser «Kopiert!», også ved trykk nummer to. Ved nektet tilgang leses meldingen om Ctrl+C, selv om fokus flyttes til feltet | 2026-12-10 | Henrik (VoiceOver, Chrome, macOS) | **delvis ok, kjent avvik.** Prøvd på `main` (`b069ae3`, etter rettingen i #151) i en ren klone, med et brev laget i appen (fullt utkast, formell, 5 avsnitt). «Kopiert!» ble lest ved begge trykkene. Ved nektet tilgang ble teksten markert, og meldingen om Cmd+C sto under knappen, men VoiceOver leste første avsnitt av brevet og så ingenting mer, heller ikke etter flere sekunders venting. Henrik godtok det som et kjent avvik 2026-12-10: det gjelder bare når utklippstavlen er nektet, og `assertive` og `role="alert"` ble prøvd uten å virke 2026-12-09. Første prøve 2026-12-09, før #151, var ikke ok. NVDA er ikke prøvd (issue #142) |
| Nektet utklippstavle | Åpne konsollen i utviklerverktøyene (Cmd+Option+I, fanen Console) og kjør `navigator.clipboard.writeText = () => Promise.reject(new Error("nektet"))`. Trykk knappen uten å laste siden på nytt, og prøv Cmd+C etterpå. Innstillingen «Utklippstavle» under «Nettstedsinnstillinger» i Chrome stopper ikke knappen, fordi den gjelder lesing fra utklippstavlen | Teksten i feltet markeres, og «Teksten er markert. Kopier den med Ctrl+C (Cmd+C på Mac).» står under knappen til neste trykk | 2026-12-09 | Henrik (Chrome, macOS) | ok, teksten ble markert og meldingen kom. Cmd+C kopierte teksten. Med «Utklippstavle» satt til «Blokker» kopierte knappen likevel og viste «Kopiert!» |
| Mobil | Bruk enhetsmodus i utviklerverktøyene (for eksempel iPhone), og trykk knappen. Appen kjører bare på `localhost` (`ALLOWED_HOSTS`), så en ekte telefon kan ikke prøves uten å endre innstillingene | Knappen fyller bredden, teksten kopieres, og «Kopiert!» vises | 2026-12-08 | Henrik (Chrome, macOS) | ok, med iPhone i enhetsmodus |
| Uten JavaScript | Slå av JavaScript i utviklerverktøyene og last siden på nytt | Ingen knapp. Teksten i feltet kan markeres og kopieres som vanlig | 2026-12-08 | Henrik (Chrome, macOS) | ok |
| Tastatur og 320 px | Gå til knappen med Tab, trykk Enter. Sett bredden til 320 px | Fokusringen synes. Enter kopierer. Knappen fyller bredden, og siden hopper ikke når «Kopiert!» kommer og går | 2026-12-08 | Henrik (Chrome, macOS) | ok |

## Story 7.2: Laste ned som Markdown

**Hva:** knappen «Last ned Markdown» i kortet «Last ned» i steg 4 i Chrome og Firefox (FR-23, SM-7). At filen har riktig innhold, filnavn, `Content-Type` og æ, ø og å, og at feil gir steg 4 på nytt, testes automatisk i `eksport/tests/`. Her sjekkes at nettleseren laster ned filen, og at den ser riktig ut i et annet program.

**Oppsett:** som for story 7.1 over. Brevet for eksempel A har æ, ø og å (for eksempel «Ålesund» og «Høgskolen i Fjordvik»), både som fullt utkast og som kun forslag. Før 2026-12-10 ble brevet laget i `manage.py shell` med teksten «Hilsen Ærlig Øystein Ås» (issue #185).

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Fullt utkast (Chrome) | Rett en setning i feltet, trykk «Last ned Markdown», og åpne `soknadsbrev.md` i et tekstprogram (for eksempel Notisblokk, TextEdit eller VS Code) | Filen lastes ned som `soknadsbrev.md` uten at siden byttes ut. Den har endringen, æ, ø og å er riktige, og avsnittene er skilt med én tom linje | 2026-12-08 | Henrik (Chrome, macOS) | ok, endringen og æ, ø og å var med i `soknadsbrev.md` |
| Fullt utkast (Firefox) | Som over, i Firefox | Som over | 2026-12-09 | Henrik (Firefox 162, macOS) | ok |
| Kun forslag (Chrome) | Lag brevet med kun forslag, trykk «Last ned Markdown» og åpne `brevforslag.md` | Filen heter `brevforslag.md` og har ett punkt per linje med `- ` foran, uten «– » i tillegg. Æ, ø og å er riktige | 2026-12-09 | Henrik (Chrome, macOS) | ok |
| Kun forslag (Firefox) | Som over, i Firefox | Som over | 2026-12-09 | Henrik (Firefox 162, macOS) | ok. Den første runden traff ikke appen (serverloggen hadde ingen nedlasting), så Henrik åpnet trolig en eldre `brevforslag.md` fra Chrome. Kjørt på nytt og ok |
| Tom tekst | Slett all teksten i feltet og trykk «Last ned Markdown» | Ingen fil. Steg 4 vises med «Noe må rettes» og «Skriv inn teksten før du laster ned.», lenken i boksen går til feltet, og feltet har rød kant og feilen over seg | 2026-12-09 | Henrik (Chrome, macOS) | ok |
| Uendret tekst | Last siden på nytt uten å endre noe, og trykk «Last ned Markdown» | Filen har brevet slik det står i feltet, med avsnitt eller punkter etter svarformen | 2026-12-09 | Henrik (Chrome, macOS) | ok |
| Fokus etter feil | Slett all teksten og trykk «Last ned Markdown». Trykk så lenken i «Noe må rettes» | Fokus står på boksen «Noe må rettes» når siden vises. Lenken flytter fokus til tekstfeltet | 2026-12-09 | Henrik (Chrome, macOS) | ok |
| Ny nedlasting etter feil | Etter feilen over: skriv inn tekst i feltet og trykk «Last ned Markdown» igjen | Filen lastes ned med den nye teksten | 2026-12-09 | Henrik (Chrome, macOS) | ok |
| Kopiering sender ikke skjemaet | Trykk «Kopier teksten» | Teksten kopieres som i 7.1. Ingen fil lastes ned, og siden lastes ikke på nytt | 2026-12-08 | Henrik (Chrome, macOS) | ok, «Kopiert!» og ingen nedlasting |
| Tastatur og 320 px | Gå til «Last ned Markdown» med Tab og trykk Enter. Sett bredden til 320 px | Fokusringen synes, og Enter laster ned filen. Kortet «Last ned» står under kopieringen, uten vannrett rulling, og knappen er minst 44 px høy | 2026-12-08 | Henrik (Chrome, macOS) | ok for fokusringen og 320 px. Enter på «Last ned Markdown» ble sjekket 2026-12-09 og lastet ned filen |

## Story 7.3: Laste ned som PDF

**Hva:** knappen «Last ned PDF» i kortet «Last ned» i steg 4 i Chrome og Firefox (FR-23, SM-7). At PDF-en har hele teksten med riktige tegn, filnavn, `Content-Type`, `lang` og tittel, og at feil gir steg 4 på nytt, testes automatisk i `eksport/tests/` ved at PDF-en leses med `pdfplumber`. Her sjekkes at nettleseren laster ned filen, og at den ser riktig ut i en PDF-leser.

**Oppsett:** som for story 7.2 over. Skriv gjerne inn tankestrek og anførselstegn i feltet, for eksempel `Hei – «sitat» “quote” ’`, før du laster ned.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Fullt utkast (Chrome) | Rett en setning i feltet, trykk «Last ned PDF», og åpne `soknadsbrev.pdf` i Chrome eller en annen PDF-leser (for eksempel Forhåndsvisning eller Adobe Reader) | Filen lastes ned som `soknadsbrev.pdf` uten at siden byttes ut. Den er A4 og har endringen. Æ, ø, å, tankestrek og anførselstegn er riktige, avsnittene har luft mellom seg, og «Hilsen» og navnet står på hver sin linje. Ingen overskrift, avsender eller dato | 2026-12-08 | Henrik (Chrome, macOS) | ok, `soknadsbrev.pdf` hadde endringen og så riktig ut |
| Fullt utkast (Firefox) | Som over, i Firefox | Som over | 2026-12-09 | Henrik (Firefox 162, macOS) | ok |
| Kun forslag (Chrome) | Lag brevet med kun forslag, trykk «Last ned PDF» og åpne `brevforslag.pdf` | Filen heter `brevforslag.pdf` og har en punktliste med «•» foran hvert punkt, uten «– » i tillegg. Et langt punkt fortsetter under teksten, ikke under «•». Æ, ø og å er riktige | 2026-12-09 | Henrik (Chrome, macOS) | ok, punktliste med «•» og uten «– ». Et punkt over seks linjer fortsetter under teksten. Tittelen er «Brevforslag» |
| Kun forslag (Firefox) | Som over, i Firefox | Som over | 2026-12-09 | Henrik (Firefox 162, macOS) | ok |
| Utskrift (Chrome) | Åpne `soknadsbrev.pdf`, trykk Ctrl+P (Cmd+P på Mac) og se på forhåndsvisningen med papirstørrelse A4 | Siden er A4 med like marger rundt teksten (cirka 2,5 cm). Ingen tekst er kuttet i kanten, og siden skaleres ikke ned | 2026-12-09 | Henrik (Chrome, macOS) | ok med A4 og 100 %. Utskriftsvinduet i Forhåndsvisning foreslo først 90 % |
| Flere sider | Lim inn en lang tekst nær grensen på 30 000 tegn (for eksempel samme avsnitt mange ganger), trykk «Last ned PDF» og bla gjennom filen | PDF-en har flere sider, hele teksten er med, og ingen linjer er kuttet eller dobbelt ved sideskiftene | 2026-12-09 | Henrik (Chrome, macOS) | ok, 28 850 tegn i 160 nummererte avsnitt. Alle var med, uten kuttede eller doble linjer |
| Tegn som mangler i fonten | Skriv `Hei 🦊 og 中.` i feltet, trykk «Last ned PDF» og åpne filen i en PDF-leser | Filen lastes ned uten feil. «Hei», «og» og «.» står der. «🦊» og «中» mangler eller vises som en tom boks. Skriv i resultatet hva leseren viste | 2026-12-09 | Henrik (Chrome, macOS) | ok, filen kom uten feil. «Hei», «og» og «.» står der, og 🦊 og 中 er borte (Forhåndsvisning) |
| Tittel i PDF-leseren | Åpne filen i en PDF-leser og se på tittelen i vinduet eller under Dokumentegenskaper | Tittelen er «Søknadsbrev» eller «Brevforslag», uten navn | 2026-12-09 | Henrik (Chrome, macOS) | ok, «Søknadsbrev» og ingen forfatter i inspektøren i Forhåndsvisning. Sidestørrelsen er 21,01 × 29,71 cm (A4) |
| Tom tekst | Slett all teksten i feltet og trykk «Last ned PDF» | Ingen fil. Steg 4 vises med «Noe må rettes» og «Skriv inn teksten før du laster ned.», som for Markdown | 2026-12-09 | Henrik (Chrome, macOS) | ok. Etter feilen står siden på `/resultat/brev/eksport/`, og Cmd+R sender det tomme skjemaet på nytt, så brevet kommer ikke tilbake. Det gjør det med lenken «Søknad» i fremdriftslinjen eller `/resultat/brev/` |
| Tastatur og 320 px | Gå til «Last ned PDF» med Tab og trykk Enter. Sett bredden til 320 px | Fokusringen synes, og Enter laster ned PDF-en. «Last ned PDF» står foran «Last ned Markdown», knappene brytes pent uten vannrett rulling og er minst 44 px høye | 2026-12-08 | Henrik (Chrome, macOS) | ok |

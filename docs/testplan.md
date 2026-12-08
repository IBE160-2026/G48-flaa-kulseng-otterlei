# Testplan: manuelle sjekker

Det `pytest` ikke kan måle, sjekkes for hånd i nettleseren og føres her, med dato, hvem som sjekket og resultat (AD-17, PRD §9). De automatiske testene kjøres med `pytest` fra `app/` (se README).

Hver story som trenger manuelle sjekker, får sin egen seksjon. En rad står som «ikke kjørt» til noen i gruppa har sjekket den.

## Story 0.3: Felles sideramme og designtokens

**Hva:** startsiden på `/` (NFR-7, UX-DR5, UX-DR6, UX-DR36).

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

**Venter på første side med KI-knapp eller skjema (Epic 2–4).** Startsiden har verken skjema eller KI-knapp, så disse sjekkene kan ikke kjøres ennå. Det finnes ingen testløper for JavaScript, så de sjekkes for hånd.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Venteknappen | Trykk en knapp med `data-ki` (for eksempel «Analyser») | Knappen viser «Jobber …» med en indikator, beholder fargene og har `aria-disabled="true"` | | | Venter på første side med KI-knapp/skjema (Epic 2–4) |
| Dobbeltklikk stoppes | Dobbeltklikk knappen og se i fanen Nettverk | Bare én `POST` sendes | | | Venter på første side med KI-knapp/skjema (Epic 2–4) |
| `aria-live` | Trykk knappen med skjermleser på (VoiceOver eller NVDA) | Skjermleseren leser «Jobber … Dette tar vanligvis 10–30 sekunder.» | | | Venter på første side med KI-knapp/skjema (Epic 2–4) |
| Fokus til feiloppsummeringen | Send et skjema med feil | Boksen «Noe må rettes» får fokus, og lenkene går til feltene | | | Venter på første side med KI-knapp/skjema (Epic 2–4) |

## Story 1.1: Registrere konto

**Hva:** registreringen på `/registrer/` og personvernsiden `/personvern/` i nettleseren, også bare med tastatur (FR-12, NFR-4, UX-DR26, UX-DR29, UX-DR36). De automatiske testene står i `kontoer/tests/test_registrering.py`.

**Oppsett:** start appen etter README og åpne <http://localhost:8000>. Bruk bare oppdiktede e-poster, for eksempel `emma@eksempel.no`. Vil du prøve på nytt med samme e-post, bruker du en ny adresse, fordi sletting av konto kommer i story 1.4.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Vellykket registrering | Trykk «Registrer deg» på startsiden, fyll inn e-post, et passord på minst 8 tegn og kryss av. Trykk «Registrer» | Du kommer til Min konto, som viser e-posten med små bokstaver | | | ikke kjørt |
| Bare tastatur | Last `/registrer/` og bruk bare Tab, Shift+Tab, mellomrom og Enter | Rekkefølgen er E-post, Passord, avkrysningen, lenken til personvern og «Registrer». Fokusringen synes på alt. Mellomrom krysser av, og Enter på «Registrer» sender skjemaet | | | ikke kjørt |
| Feil vises og får fokus | Registrer med et passord på 7 tegn og uten avkrysning (fyll inn e-posten, så nettleseren ikke stopper skjemaet) | Tittelen starter med «Feil: ». «Noe må rettes» får fokus og viser begge feilene. Lenkene i boksen flytter fokus til feltet. Feilen står også under feltet, og passordfeltet er tomt | | | ikke kjørt |
| Dobbel e-post | Registrer samme e-post på nytt med store bokstaver i et privat vindu (så du ikke er logget inn) | «Denne e-posten er allerede registrert.» ved feltet og i boksen | | | ikke kjørt |
| Avkrysningen | Mål avkrysningen og etiketten med inspektøren, og trykk på etiketten | Boksen og etiketten er til sammen minst 44 px høye, og et trykk på etiketten krysser av | | | ikke kjørt |
| Personvernsiden | Trykk «Les hvordan appen behandler CV-en din» uten å være logget inn | Siden åpnes og forklarer hva som lagres, hvor lenge, hva som sendes til KI, navn og kontaktinformasjon i CV-teksten, at KI-tjenesten er Claude fra Anthropic, og at alt kan slettes | | | ikke kjørt |
| 320 px og mørk modus | Sett bredden til 320 px, og slå på mørk modus | Ingen vannrett rulling. Feltene, avkrysningen og feilene er lesbare | | | ikke kjørt |

## Story 1.2: Logge inn og ut

**Hva:** Logg inn på `/logg-inn/`, Logg ut i topplinjen og meldingen om utløpt økt i nettleseren, også bare med tastatur og med tilbakeknappen (FR-13, FR-14, UX-DR3, UX-DR34). De automatiske testene står i `kontoer/tests/test_innlogging.py`, `kjerne/tests/test_utlopt_okt.py` og `kjerne/tests/test_topplinje.py`.

**Oppsett:** start appen etter README og lag en konto med en oppdiktet e-post, for eksempel `emma@eksempel.no`. Logg ut før sjekkene som starter utlogget.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Vellykket innlogging | Trykk «Logg inn» på startsiden, skriv e-posten med store bokstaver og et mellomrom først, og riktig passord. Trykk «Logg inn» | Du kommer til Min konto. Topplinjen viser «Min konto» og «Logg ut» til høyre | | | ikke kjørt |
| Feil passord og ukjent e-post | Logg inn med feil passord, og så med en e-post som ikke finnes | Begge gangene: tittelen starter med «Feil: », og «Noe må rettes» viser «Feil e-post eller passord.». Passordfeltet er tomt | | | ikke kjørt |
| Bare tastatur | Last `/logg-inn/` og bruk bare Tab, Shift+Tab og Enter. Logg inn, og gå så med Tab til «Logg ut» og trykk Enter | Rekkefølgen starter med «Hopp til innhold», og i skjemaet er den E-post, Passord, «Logg inn» og lenken til registreringen. Fokusringen synes på alt. Enter på «Logg ut» logger ut og sender til Logg inn | | | ikke kjørt |
| Tilbakeknappen etter utlogging | Logg inn, åpne Min konto, trykk «Logg ut», og trykk så tilbakeknappen i nettleseren | Nettleseren viser ikke Min konto fra hurtigbufferen. Du sendes til Logg inn, og e-posten din vises ikke | | | ikke kjørt |
| Utløpt økt | Logg inn, og slett kaka `sessionid` i nettleseren og erstatt den med en tilfeldig verdi (Utviklerverktøy → Application → Cookies), eller slett økten i databasen. Last Min konto på nytt | Du kommer til Logg inn med «Du ble logget ut. Logg inn igjen. Det du limte inn, ble ikke lagret.». Last siden på nytt: meldingen er borte | | | ikke kjørt |
| Uten økt | Åpne `/min-konto/` i et privat vindu | Du kommer til Logg inn uten melding | | | ikke kjørt |
| Topplinjen, 320 px og 44 px | Logg inn, sett bredden til 320 px og mål «Min konto» og «Logg ut» med inspektøren | Begge står til høyre (eller på egen linje) uten hamburgermeny og uten vannrett rulling. Hver er minst 44 px høy. «Logg ut» ser ut som en lenke | | | ikke kjørt |
| Mørk modus | Slå på mørk modus og se på Logg inn, topplinjen og meldingen om utløpt økt | Teksten og lenkene er lesbare | | | ikke kjørt |

## Story 1.3: Min konto med personverninformasjon

**Hva:** at Min konto viser e-posten og personverntekst fra maldelen `kontoer/personvern.html` (NFR-4, UX-DR27). De automatiske testene står i `kontoer/tests/test_min_konto.py`.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Min konto | Logg inn og trykk «Min konto» i topplinjen | E-posten din står øverst, og under står den samme teksten som på `/personvern/`, med overskriftene «Hva appen lagrer», «Hvor lenge det lagres», «Hva som sendes til KI-tjenesten», «Navn og kontaktinformasjon i CV-en» og «Slette alt». Avsnittet «Slette alt» lover sletting i Min konto, som først kommer med story 1.4 og 2.5. Det er ikke en feil i 1.3 | | | ikke kjørt |

## Story 1.4: Slette konto

**Hva:** «Slett konto» i Min konto, bekreftelsessiden `/min-konto/slett-konto/` og meldingen etterpå i nettleseren, også bare med tastatur og med tilbakeknappen (FR-17, UX-DR28). De automatiske testene står i `kontoer/tests/test_slett_konto.py` og `tests/test_slett_konto_data.py`.

**Oppsett:** start appen etter README og lag en konto med en oppdiktet e-post, for eksempel `emma@eksempel.no`. Kontoen slettes i sjekkene, så lag en ny før hver sjekk som sletter.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Hele flyten | Logg inn, åpne Min konto og trykk den grå knappen «Slett konto» nederst. Trykk den røde knappen «Slett konto» på neste side | Bekreftelsessiden har overskriften «Slett konto» og teksten «Er du sikker? Dette kan ikke angres. …». Etter slettingen kommer du til Logg inn med «Kontoen din er slettet.». Innlogging med samme e-post og passord gir «Feil e-post eller passord.», og e-posten kan registreres på nytt | | | ikke kjørt |
| Avbryt | Åpne bekreftelsessiden og trykk «Avbryt» | Du kommer tilbake til Min konto, fortsatt innlogget. Ingenting er slettet | | | ikke kjørt |
| Bare tastatur | Fra Min konto: gå med Tab til «Slett konto» og trykk Enter. På bekreftelsessiden: Tab til «Avbryt» og så til den røde knappen | Fokusringen synes på lenken og begge knappene. Enter på «Avbryt» går til Min konto, og Enter på den røde knappen sletter kontoen | | | ikke kjørt |
| 320 px | Sett bredden til 320 px og se på seksjonen «Slett konto» i Min konto og på bekreftelsessiden | Ingen vannrett rulling. Knappene er minst 44 px høye og brytes pent | | | ikke kjørt |
| Mørk modus | Slå på mørk modus og se på Min konto, bekreftelsessiden og meldingen på Logg inn | Teksten, den grå og den røde knappen og meldingen er lesbare | | | ikke kjørt |
| Tilbakeknappen etter sletting | Slett kontoen, og trykk tilbakeknappen i nettleseren én eller flere ganger, til Min konto og bekreftelsessiden | Nettleseren viser ikke sidene fra hurtigbufferen. Du sendes til Logg inn, og e-posten vises ikke | | | ikke kjørt |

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

## Story 5.3: Vise søknaden i steg 4

**Hva:** steg 4 på `/resultat/brev/` i nettleseren: ✓-merket, «Utkastet er klart» eller «Forslagene er klare», KI-varselet og brevet, i lys og mørk modus og med redusert bevegelse (FR-6, FR-7, UX-DR21). Innholdet testes automatisk i `analyse/tests/test_brev.py`.

**Oppsett:** som for story 7.1 under.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Brevet vises (Chrome) | Logg inn og åpne <http://localhost:8000/resultat/brev/> | «Utkastet er klart», ✓-merket, KI-varselet og brevet i tekstfeltet | 2026-12-08 | Henrik (Chrome, macOS) | ok |
| Lys og mørk modus | Bytt mellom lys og mørk modus i operativsystemet og last siden på nytt | Teksten er lett å lese i begge, og ✓-merket og kortene har riktige farger | | | ikke kjørt |
| Redusert bevegelse | Slå på «Reduser bevegelse» i operativsystemet og åpne steg 4 rett etter at et nytt brev er laget | ✓-merket står stille og skaleres ikke inn | | | ikke kjørt |
| Kun forslag | Logg inn med en bruker som har kun forslag | «Forslagene er klare» og punktene med «– » foran i feltet | | | ikke kjørt |

## Story 5.7: Start ny søknad

**Hva:** lenken «Start ny søknad» nederst i steg 4 og bekreftelsessiden `/ny-soknad/` i nettleseren, også bare med tastatur og ved dobbeltklikk (FR-16, UX-DR25). At `GET` ikke sletter noe, at `POST` sletter `Analyse`, `Brev` og `CVForbedring` og beholder `CV`, at andre brukeres rader står igjen, og at lenken ligger utenfor eksportskjemaet, testes automatisk i `analyse/tests/test_ny_soknad.py` og `analyse/tests/test_brev.py`.

**Oppsett:** som for story 7.1 under: lag et brev i `cd app && .venv/bin/python manage.py shell` med oppdiktede data, og åpne <http://localhost:8000/resultat/brev/>. Brevet slettes i sjekkene, så lag `Analyse` og `Brev` på nytt med den samme `CV`-en før hver sjekk som sletter. `/cv/` finnes ikke før story 2.2, så adressen etter slettingen gir 404 til da.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Hele flyten | Trykk «Start ny søknad» nederst i steg 4, under kortet «Last ned». Trykk «Start ny søknad» på bekreftelsessiden | Bekreftelsessiden har overskriften «Start ny søknad», teksten «Analysen og utkastet slettes. CV-en beholdes.» og en blå hovedknapp, ikke rød. Etterpå er adressen `/cv/` (404 til story 2.2), uten melding. I `manage.py shell` finnes `CV`, men ingen `Analyse` for brukeren | 2026-12-08 | Henrik (Chrome, macOS) | ok. Bekreftelsen kom, og etter «Start ny søknad» kom 404 på `/cv/`, som forventet til story 2.2 er flettet |
| Avbryt | Rett en setning i feltet i steg 4, trykk «Start ny søknad» og så «Avbryt» | Du kommer tilbake til steg 4 med brevet. Endringen i feltet er borte (den lagres aldri), og ingenting er slettet | 2026-12-08 | Henrik (Chrome, macOS) | ok, tilbake til steg 4 med brevet. Ikke sjekket at en endring i feltet forsvant |
| Dobbeltklikk | Dobbeltklikk raskt på «Start ny søknad» på bekreftelsessiden | Skjemaet sendes én gang. Du kommer til `/cv/` uten feilside fra appen, og `CV` finnes | | | ikke kjørt |
| Bare tastatur | I steg 4: gå med Tab til «Start ny søknad» og trykk Enter. På bekreftelsessiden: Tab til «Avbryt» og så til «Start ny søknad» | Fokusringen synes på lenken og begge knappene. Enter på «Avbryt» går til steg 4, og Enter på «Start ny søknad» sletter analysen og går til `/cv/` | | | ikke kjørt |
| 320 px | Sett bredden til 320 px og se på bunnen av steg 4 og på bekreftelsessiden | Ingen vannrett rulling. Knappene er minst 44 px høye og brytes pent | | | ikke kjørt |
| Tilbakeknappen | Slett analysen, og trykk tilbakeknappen i nettleseren til bekreftelsessiden | Nettleseren viser ikke siden fra hurtigbufferen. Uten analyse sendes du videre til det siste steget du kan nå (`/analyse/`, 404 til Epic 3) | | | ikke kjørt |

## Story 7.1: Kopiere teksten

**Hva:** knappen «Kopier teksten» i steg 4 (`static/js/kopier.js`) i Chrome og Firefox (FR-22, UX-DR22, AD-17). Kopieringen er JavaScript og har ingen automatisk test. At steg 4 har `data-kopier`, statusområdet og `kopier.js`, testes i `analyse/tests/test_brev.py`.

**Oppsett:** start appen etter README, registrer `test@eksempel.no` og logg inn. Ingenting i appen lager et brev før story 5.4, så lag et i `cd app && .venv/bin/python manage.py shell` med oppdiktede data:

```python
from kontoer.models import Bruker; from dokumenter.models import CV; from analyse.models import Analyse, Brev
b = Bruker.objects.get(email="test@eksempel.no")
a = Analyse.objects.create(cv=CV.objects.create(bruker=b, filnavn="cv.txt", fil=b"x", tekst="x"))
Brev.objects.create(analyse=a, avsnitt=["Første avsnitt.", "Andre avsnitt."])
```

For å prøve kun forslag sletter du brevet med `a.brev.delete()` og lager det på nytt med `Brev.objects.create(analyse=a, svarform="kun_forslag", punkter=["Første punkt.", "Andre punkt."])`. Åpne <http://localhost:8000/resultat/brev/>. Nettleseren gir tilgang til utklippstavlen på `localhost`, `127.0.0.1` og `https`.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Kopier med endringer (Chrome) | Rett en setning i feltet, trykk «Kopier teksten» og lim inn i et annet program (for eksempel Word eller Notisblokk) | Den innlimte teksten har endringen, og avsnittene er skilt med en tom linje. Ved kun forslag står hvert punkt på egen linje med «– » foran. «Kopiert!» står under knappen og forsvinner etter cirka 3 sekunder | 2026-12-08 | Henrik (Chrome, macOS) | ok, «Kopiert!» og hele teksten kom med da den ble limt inn. Kopiert før teksten ble endret |
| Kopier med endringer (Firefox) | Som over, i Firefox | Som over | | | ikke kjørt |
| Skjermleser | Trykk knappen med VoiceOver eller NVDA på, både når kopieringen lykkes og når den er nektet (se under) | Skjermleseren leser «Kopiert!», også ved trykk nummer to. Ved nektet tilgang leses meldingen om Ctrl+C, selv om fokus flyttes til feltet | | | ikke kjørt |
| Nektet utklippstavle | Chrome: trykk på hengelåsen ved adressen, velg «Nettstedsinnstillinger» og sett «Utklippstavle» til «Blokker». Last siden på nytt og trykk knappen | Teksten i feltet markeres, og «Teksten er markert. Kopier den med Ctrl+C (Cmd+C på Mac).» står under knappen til neste trykk | | | ikke kjørt |
| Mobil | Bruk enhetsmodus i utviklerverktøyene (for eksempel iPhone), og trykk knappen. Appen kjører bare på `localhost` (`ALLOWED_HOSTS`), så en ekte telefon kan ikke prøves uten å endre innstillingene | Knappen fyller bredden, teksten kopieres, og «Kopiert!» vises | | | ikke kjørt |
| Uten JavaScript | Slå av JavaScript i utviklerverktøyene og last siden på nytt | Ingen knapp. Teksten i feltet kan markeres og kopieres som vanlig | | | ikke kjørt |
| Tastatur og 320 px | Gå til knappen med Tab, trykk Enter. Sett bredden til 320 px | Fokusringen synes. Enter kopierer. Knappen fyller bredden, og siden hopper ikke når «Kopiert!» kommer og går | | | ikke kjørt |

## Story 7.2: Laste ned som Markdown

**Hva:** knappen «Last ned Markdown» i kortet «Last ned» i steg 4 i Chrome og Firefox (FR-23, SM-7). At filen har riktig innhold, filnavn, `Content-Type` og æ, ø og å, og at feil gir steg 4 på nytt, testes automatisk i `eksport/tests/`. Her sjekkes at nettleseren laster ned filen, og at den ser riktig ut i et annet program.

**Oppsett:** som for story 7.1 over. Lag et brev med æ, ø og å, for eksempel `Brev.objects.create(analyse=a, avsnitt=["Hei, jeg søker stillingen.", "Hilsen Ærlig Øystein Ås"])`, og for kun forslag `Brev.objects.create(analyse=a, svarform="kun_forslag", punkter=["Nevn Python-prosjektet.", "Spør om opplæring i SQL?"])`. Åpne <http://localhost:8000/resultat/brev/>.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Fullt utkast (Chrome) | Rett en setning i feltet, trykk «Last ned Markdown», og åpne `soknadsbrev.md` i et tekstprogram (for eksempel Notisblokk, TextEdit eller VS Code) | Filen lastes ned som `soknadsbrev.md` uten at siden byttes ut. Den har endringen, æ, ø og å er riktige, og avsnittene er skilt med én tom linje | 2026-12-08 | Henrik (Chrome, macOS) | ok, endringen og æ, ø og å var med i `soknadsbrev.md` |
| Fullt utkast (Firefox) | Som over, i Firefox | Som over | | | ikke kjørt |
| Kun forslag (Chrome) | Lag brevet med kun forslag, trykk «Last ned Markdown» og åpne `brevforslag.md` | Filen heter `brevforslag.md` og har ett punkt per linje med `- ` foran, uten «– » i tillegg. Æ, ø og å er riktige | | | ikke kjørt |
| Kun forslag (Firefox) | Som over, i Firefox | Som over | | | ikke kjørt |
| Tom tekst | Slett all teksten i feltet og trykk «Last ned Markdown» | Ingen fil. Steg 4 vises med «Noe må rettes» og «Skriv inn teksten før du laster ned.», lenken i boksen går til feltet, og feltet har rød kant og feilen over seg | | | ikke kjørt |
| Uendret tekst | Last siden på nytt uten å endre noe, og trykk «Last ned Markdown» | Filen har brevet slik det står i feltet, med avsnitt eller punkter etter svarformen | | | ikke kjørt |
| Fokus etter feil | Slett all teksten og trykk «Last ned Markdown». Trykk så lenken i «Noe må rettes» | Fokus står på boksen «Noe må rettes» når siden vises. Lenken flytter fokus til tekstfeltet | | | ikke kjørt |
| Ny nedlasting etter feil | Etter feilen over: skriv inn tekst i feltet og trykk «Last ned Markdown» igjen | Filen lastes ned med den nye teksten | | | ikke kjørt |
| Kopiering sender ikke skjemaet | Trykk «Kopier teksten» | Teksten kopieres som i 7.1. Ingen fil lastes ned, og siden lastes ikke på nytt | 2026-12-08 | Henrik (Chrome, macOS) | ok, «Kopiert!» og ingen nedlasting |
| Tastatur og 320 px | Gå til «Last ned Markdown» med Tab og trykk Enter. Sett bredden til 320 px | Fokusringen synes, og Enter laster ned filen. Kortet «Last ned» står under kopieringen, uten vannrett rulling, og knappen er minst 44 px høy | | | ikke kjørt |

## Story 7.3: Laste ned som PDF

**Hva:** knappen «Last ned PDF» i kortet «Last ned» i steg 4 i Chrome og Firefox (FR-23, SM-7). At PDF-en har hele teksten med riktige tegn, filnavn, `Content-Type`, `lang` og tittel, og at feil gir steg 4 på nytt, testes automatisk i `eksport/tests/` ved at PDF-en leses med `pdfplumber`. Her sjekkes at nettleseren laster ned filen, og at den ser riktig ut i en PDF-leser.

**Oppsett:** som for story 7.2 over. Skriv gjerne inn tankestrek og anførselstegn i feltet, for eksempel `Hei – «sitat» “quote” ’`, før du laster ned.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Fullt utkast (Chrome) | Rett en setning i feltet, trykk «Last ned PDF», og åpne `soknadsbrev.pdf` i Chrome eller en annen PDF-leser (for eksempel Forhåndsvisning eller Adobe Reader) | Filen lastes ned som `soknadsbrev.pdf` uten at siden byttes ut. Den er A4 og har endringen. Æ, ø, å, tankestrek og anførselstegn er riktige, avsnittene har luft mellom seg, og «Hilsen» og navnet står på hver sin linje. Ingen overskrift, avsender eller dato | 2026-12-08 | Henrik (Chrome, macOS) | ok, `soknadsbrev.pdf` hadde endringen og så riktig ut |
| Fullt utkast (Firefox) | Som over, i Firefox | Som over | | | ikke kjørt |
| Kun forslag (Chrome) | Lag brevet med kun forslag, trykk «Last ned PDF» og åpne `brevforslag.pdf` | Filen heter `brevforslag.pdf` og har en punktliste med «•» foran hvert punkt, uten «– » i tillegg. Et langt punkt fortsetter under teksten, ikke under «•». Æ, ø og å er riktige | | | ikke kjørt |
| Kun forslag (Firefox) | Som over, i Firefox | Som over | | | ikke kjørt |
| Utskrift (Chrome) | Åpne `soknadsbrev.pdf`, trykk Ctrl+P (Cmd+P på Mac) og se på forhåndsvisningen med papirstørrelse A4 | Siden er A4 med like marger rundt teksten (cirka 2,5 cm). Ingen tekst er kuttet i kanten, og siden skaleres ikke ned | | | ikke kjørt |
| Flere sider | Lim inn en lang tekst nær grensen på 30 000 tegn (for eksempel samme avsnitt mange ganger), trykk «Last ned PDF» og bla gjennom filen | PDF-en har flere sider, hele teksten er med, og ingen linjer er kuttet eller dobbelt ved sideskiftene | | | ikke kjørt |
| Tegn som mangler i fonten | Skriv `Hei 🦊 og 中.` i feltet, trykk «Last ned PDF» og åpne filen i en PDF-leser | Filen lastes ned uten feil. «Hei», «og» og «.» står der. «🦊» og «中» mangler eller vises som en tom boks. Skriv i resultatet hva leseren viste | | | ikke kjørt |
| Tittel i PDF-leseren | Åpne filen i en PDF-leser og se på tittelen i vinduet eller under Dokumentegenskaper | Tittelen er «Søknadsbrev» eller «Brevforslag», uten navn | | | ikke kjørt |
| Tom tekst | Slett all teksten i feltet og trykk «Last ned PDF» | Ingen fil. Steg 4 vises med «Noe må rettes» og «Skriv inn teksten før du laster ned.», som for Markdown | | | ikke kjørt |
| Tastatur og 320 px | Gå til «Last ned PDF» med Tab og trykk Enter. Sett bredden til 320 px | Fokusringen synes, og Enter laster ned PDF-en. «Last ned PDF» står foran «Last ned Markdown», knappene brytes pent uten vannrett rulling og er minst 44 px høye | | | ikke kjørt |

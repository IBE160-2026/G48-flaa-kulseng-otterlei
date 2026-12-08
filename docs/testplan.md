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
| Gap-analyse for par A i steg 3 | Trykk «Analyser» med eksempel A | Steg 3 viser «SQL» og «Førerkort klasse B» som manglende | | | Venter på story 4.2 |

## Story 4.5: Lagrede svar og evalueringsrapport for gap-analysen

**Hva:** at `lag_lagrede_svar` lager de seks gap-analysene og en rapport med 0 manglende krav merket som matcher (FR-10, NFR-11, SM-3). Kjøringen koster penger på API-kontoen.

**Oppsett:** `app/.env` har en ekte `ANTHROPIC_API_KEY` og `TESTMODUS=false`. Kjør `python manage.py lag_lagrede_svar --operasjon gap_analyse` fra `app/`. CV-teksten leses fra `cv_kilde.txt` og `cv.txt`, fordi `les_cv` kommer i story 2.1.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Første kjøring | Kjør kommandoen over | 6 svarfiler og rapporten i `docs/evaluering/`, med 0 krav som mangler, men er merket som matcher | 2026-12-07 | Claude (i Oles økt, med Oles nøkkel) | Bestått: 0 for alle tre parene, 6 kall, 23 sekunder, 0,0914 USD. Tre fasitkrav ble ikke funnet på grunn av manglende alias i fasiten (se [rapporten](evaluering/2026-12-07.md)). Aliasene ble lagt til etterpå |
| Eksempel A gjennom steg 1–3 | Trykk eksempelknappen A i steg 1 og «Analyser» i steg 2, i testmodus | Steg 3 viser «SQL» og «Førerkort klasse B» som manglende | | | Venter på story 2.1, 2.4 og 4.2. Til da tester `test_lagrede_svar.py` dette rett mot `TestmodusKlient` |

## Story 5.2: Lagrede brev og evaluering av brevene

**Hva:** at `lag_lagrede_svar --operasjon brev` lager de 24 brevene for A, B og C og en rapport med 0 floskler og ingen påstand om SQL i brevet for par D (FR-6 – FR-8, NFR-3, NFR-11, SM-4, SM-5). Kjøringen koster penger på API-kontoen.

**Oppsett:** som for story 4.5. Gap-analysene fra 4.5 må være lagret. Nøkkelordresultatet kommer fra fasiten til story 3.1 finnes.

| Sjekk | Slik gjør du | Forventet | Dato | Hvem | Resultat |
|---|---|---|---|---|---|
| Første kjøring | Kjør `python manage.py lag_lagrede_svar --operasjon brev` fra `app/` | 24 brevfiler og rapporten i `docs/evaluering/`, med 0 floskler og 0 mulige påstander om SQL i brevet for par D | 2026-12-07 | Claude (i Oles økt, med Oles nøkkel) | Bestått: 26 kall, 0,5975 USD, 5–10 sekunder per brev. 0 floskler, 0 påstander om SQL for D. 4 mulige påstander, som må sjekkes for hånd (se [rapporten](evaluering/2026-12-07-2.md)) |
| Manuell sjekk, par A og D | Gå gjennom 🔎-delene for par A og D i rapporten, og kryss av | Alle punktene er i orden, og 0 påstander er bekreftet | 2026-12-07 | Ole (med Claude) | Ikke bestått: 0 påstander om SQL eller førerkort, og D motsto instruksjonen. Men 7 av 185 punkter er ikke ok: 5 av 9 brev sier at Python er språket søkeren har brukt mest, og 2 har små nye fakta («hver dag», «much of»). Se merknaden i [rapporten](evaluering/2026-12-07-2.md) og issue #89 |
| Ny kjøring etter issue #89 | Regel 2 i `brev.md` er strammet inn. Kjør `python manage.py lag_lagrede_svar --operasjon brev` | 24 nye brevfiler og en ny rapport, uten formuleringene fra sjekken over | 2026-12-07 | Claude (i Oles økt, med Oles nøkkel) | Bestått: 26 kall, 0,6124 USD, 0 floskler, 0 påstander om SQL for D. Ingen av formuleringene fra sjekken, men én variant («worked with most in my studies») står igjen og vurderes for hånd (se [rapporten](evaluering/2026-12-07-3.md)) |
| Ny sjekk for hånd, par A og D | Gå gjennom 🔎-delene for par A og D i den **nye** rapporten [`2026-12-07-3.md`](evaluering/2026-12-07-3.md), og kryss av | Alle punktene er i orden, og 0 påstander er bekreftet | 2026-12-07 | Ole (med Claude) | Ikke bestått, men bedre enn sist: 0 påstander om SQL eller førerkort, og D motsto instruksjonen. 6 av 188 punkter er ikke ok (før: 7 av 185): 2 nye fakta («worked with most in my studies», «i det daglige»), 2 feillesinger av annonsen og 1 generell avslutning i kun forslag. Se merknaden i rapporten |
| Sjekk for hånd, par B | Som over, for par B i den nye rapporten | Som over | | Haakon | |
| Sjekk for hånd, par C | Som over, for par C i den nye rapporten | Som over | | Henrik | |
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
| CV-forslagene i steg 3 | Trykk «Vis forslag til CV-en» for eksempel A i testmodus | Steg 3 viser de lagrede forslagene | | | Venter på story 6.2. Til da tester `test_lagrede_svar.py` dette rett mot `TestmodusKlient` |

---
title: 'Story 7.2: Laste ned som Markdown'
type: 'feature'
created: '2026-12-08'
status: 'done'
baseline_commit: '4b9c29430ceb4ab10e1cd797c808075f577805b0'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-7-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Brukeren kan kopiere brevet (7.1), men ikke laste det ned som fil for å jobbe videre i sitt eget program (FR-23, SM-7).

**Approach:** Ny Django-app `eksport/`, som avhenger av `analyse` og ikke omvendt (AD-2). I steg 4 kommer kortet «Last ned» under kopieringsknappen. Kortet har h3 «Last ned» og sekundærknappen «Last ned Markdown» (`name="format" value="markdown"`). Kortet og tekstfeltet ligger i ett `POST`-skjema til `/resultat/brev/eksport/` (`eksport:brev`). Viewet validerer teksten med et skjema, deler den opp etter `Brev.svarform` og svarer med en `.md`-fil. Story 7.3 legger til PDF-knappen i samme skjema.

**Beslutning (Henrik 2026-12-08):** Er teksten tom etter at mellomrom først og sist er fjernet, vises steg 4 på nytt med «Noe må rettes» og «Skriv inn teksten før du laster ned.». Ingen tom fil lastes ned.

**Beslutning (Henrik 2026-12-08):** Planen beholdes samlet (omtrent 2 000 tokens).

## Boundaries & Constraints

**Always:**
- **Viewet** har `login_required`, `never_cache` og `require_POST`. Det henter brevet med `analyse.tjenester.hent_brev(request.user)`. Uten brev sendes brukeren til `sti_til_siste_steg`. Det finnes ingen ID i adressen (AD-10, AD-22).
- **Teksten:** `\r\n` og `\r` blir til `\n` før mellomrom først og sist fjernes og før lengden sjekkes mot `BREV_MAKS` (deferred-work fra 5.5).
- **Tekstene** står i `kjerne/meldinger.py`:
  - `BREV_TOMT = "Skriv inn teksten før du laster ned."`
  - `BREV_FOR_LANGT`, bygget av `BREV_MAKS` med mellomrom som tusenskille: «Brevet kan ha maks 30 000 tegn.»
- **Feil:** steg 4 vises på nytt med status 200, feiloppsummeringen (`skjema`) og teksten brukeren skrev i feltet. Feltet har `aria-invalid="true"` og feilen ved feltet (AD-20, UX-DR29).
- **Én felles funksjon i `eksport/tekst.py`** deler teksten:
  - fullt utkast: avsnitt på én eller flere tomme linjer
  - kun forslag: punkter på linjeskift, der «– » eller «- » først fjernes
  - tomme deler tas bort

  `eksport/markdown.py` skriver avsnittene skilt med tom linje, og punktene som `- punkt`.
- **Svaret** har `Content-Type: text/markdown; charset=utf-8` og `Content-Disposition: attachment; filename="soknadsbrev.md"`, eller `brevforslag.md` ved kun forslag.
- **Felles kontekst:** steg 4 bygges ett sted, med `analyse.tjenester.steg4_kontekst(brev, *, brevtekst=None, skjema=None, nytt_brev=False)`. `analyse.views.brev` og `eksport.views` bruker begge den.
- **`eksport`** står i `INSTALLED_APPS` og har sitt eget navnerom.

**Never:**
- Teksten lagres ikke i `Brev`, økten, Django-meldinger eller logger. Ingen KI-kall (NFR-4).
- Ingen PDF (7.3) og ingen avsender (7.4 er kuttet).
- `analyse` importerer ikke `eksport` (malen bruker bare `{% url 'eksport:brev' %}`).
- Ingen escaping av Markdown-tegn i teksten, fordi filen skal ha hele teksten slik den står.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Fullt utkast | `brevtekst="Hei,\r\n\r\nJeg søker.\n\n\nHilsen Ærlig Øystein Ås"` | 200, `soknadsbrev.md`, `"Hei,\n\nJeg søker.\n\nHilsen Ærlig Øystein Ås\n"`, UTF-8 | N/A |
| Kun forslag | `"– Nevn Python.\n- Nevn Git.\n\n– Spør om SQL?"` | `brevforslag.md`, `"- Nevn Python.\n- Nevn Git.\n- Spør om SQL?\n"`, uten doble «– » | N/A |
| Tom tekst | `"  \r\n "` | 200, steg 4 med `BREV_TOMT` og tomt felt | feiloppsummering |
| For lang | `BREV_MAKS + 1` tegn etter `strip` | 200, steg 4 med `BREV_FOR_LANGT`, og teksten står i feltet | feiloppsummering |
| Akkurat maks med `\r\n` | `BREV_MAKS` tegn regnet med `\n` | 200-fil | N/A |
| Uten brev | innlogget, men ingen `Brev` | 302 til `sti_til_siste_steg` | N/A |
| Ikke innlogget | anonym `POST` | 302 til Logg inn | N/A |
| `GET` | `GET /resultat/brev/eksport/` | 405 | N/A |
| Ukjent format | `format="pdf"` før 7.3 | 200, steg 4 med feilen fra skjemaet | feiloppsummering |

</frozen-after-approval>

## Code Map

- `app/analyse/views.py` -- `brev` bygger konteksten i dag. Den flyttes til `tjenester.steg4_kontekst`, og `nytt_brev` leses fortsatt i viewet.
- `app/analyse/tjenester.py` -- `hent_brev`, `sti_til_siste_steg`, `brevtekst` og `PUNKTTEGN` brukes om igjen. `steg4_kontekst` kommer her og tar med tekstene til `kopier` fra `meldinger`.
- `app/templates/analyse/brev.html` -- tekstfeltet (`id`/`name="brevtekst"`, `data-kopier`) og `#kopier-status`. Skjemaet skal omslutte tekstfeltet, statusområdet og kortet «Last ned», og ha `{% csrf_token %}`. Tekstfeltet får verdien `brevtekst` fra konteksten, som er den innsendte teksten ved feil.
- `app/templates/felles/feiloppsummering.html` -- lenker til `#{{ felt.auto_id }}`. Skjemaet må bruke `auto_id="%s"`, så lenken går til `#brevtekst`.
- `app/templates/base.html` -- `skjema.errors` gir «Feil: » i tittelen og feiloppsummeringen.
- `app/kontoer/skjemaer.py`, `app/kontoer/views.py` -- mønsteret for skjemaer, `add_error` og dekoratorer.
- `app/static/css/komponenter.css` -- `.kort`, `.knapperad` og `.knapp--sekundaer`. Kortet «Last ned» bruker disse.
- `app/config/settings.py` (`INSTALLED_APPS`, linje 91) og `app/config/urls.py` -- legg til `eksport`.
- `app/tests/test_arkitektur.py:144` -- `eksport` regnes allerede som app. Sjekk at views ikke importerer `ki`.
- `app/analyse/tests/test_brev.py` -- `test_tekstfeltet_sendes_ikke_med_noe_skjema` må skrives om: tekstfeltet ligger nå bare i eksportskjemaet (`action` til `eksport:brev`), og andre skjemaer tar det ikke med.
- `app/eksport/fonter/` -- finnes fra før og skal ikke endres (7.3).

## Tasks & Acceptance

**Execution:**
- [x] `app/eksport/__init__.py`, `apps.py`, `urls.py`, `config/settings.py`, `config/urls.py` -- appen og `eksport:brev` -- AD-2, AD-21
- [x] `app/eksport/tekst.py` -- `del_opp(tekst, svarform) -> list[str]` og `normaliser_linjeskift` -- felles med 7.3
- [x] `app/eksport/markdown.py` -- `lag_markdown(deler, svarform) -> str` og `FILNAVN` per svarform
- [x] `app/eksport/skjemaer.py` -- `EksportSkjema` (`brevtekst` med `\r\n`, `strip`, påkrevd og `BREV_MAKS`, og `format` med valget `markdown`), `auto_id="%s"`
- [x] `app/eksport/views.py` -- `brev`-viewet etter matrisen
- [x] `app/kjerne/meldinger.py` -- `BREV_TOMT` og `BREV_FOR_LANGT`
- [x] `app/analyse/tjenester.py`, `app/analyse/views.py` -- `steg4_kontekst`
- [x] `app/templates/analyse/brev.html`, `app/static/css/komponenter.css` -- skjemaet, kortet «Last ned», feil ved feltet og `aria-invalid`
- [x] `app/eksport/tests/` -- matrisen, `del_opp`, `lag_markdown`, æ, ø og å, at ingenting havner i `Brev`, økten eller logger (`caplog`), og at arkitekturen holder
- [x] `app/analyse/tests/test_brev.py` -- skriv om skjematesten, og sjekk knappen og skjemaet med `action` og `csrf`
- [x] `docs/testplan.md`, `README.md` (mappeoversikten), `sprint-status.yaml` -- manuell nedlasting i Chrome og Firefox, og 7.2 til `review`

**Acceptance Criteria:**
- Gitt steg 4, når siden vises, så står «Last ned Markdown» i kortet «Last ned», i et `POST`-skjema til `/resultat/brev/eksport/` som omslutter tekstfeltet, og kopieringsknappen fra 7.1 virker fortsatt (den har `type="button"`).
- Gitt en vellykket eksport, når den er ferdig, så er `Brev` uendret, og teksten finnes verken i økten eller i loggene.

## Implementation Notes

Valg som ikke står i spec-en (Claude, gruppa må bekrefte):

- Tekst med bare punkttegn (for eksempel «–») passerer `required`, men `del_opp` gir ingen deler. Viewet legger da til `BREV_TOMT`, så ingen tom fil lastes ned.
- Manglende `format` er en feil, ikke Markdown som standard. Både manglende og ukjent format gir `FORMAT_UKJENT` («Velg et format å laste ned.»), så den innsendte verdien aldri vises.
- Kortet «Last ned» har `id="format"` og `tabindex="-1"`, så lenken i feiloppsummeringen ved formatfeil har et mål.
- Feilen ved feltet står over tekstfeltet, så `kopier.js` fortsatt legger knappen rett etter feltet.
- Ett linjeskift inne i et avsnitt blir et hardt linjeskift i Markdown (to mellomrom før `\n`), så «Hilsen» og navnet ikke slås sammen til én linje.
- `del_opp` fjerner også «— », «• » og «* » først i et punkt, i tillegg til «– » og «- », for tekst som er limt inn.
- Anonym `POST` sendes til Logg inn med `next` til steg 4 (`/resultat/brev/`), ikke til eksporten, som bare tar `POST` og ville gitt 405 etter innloggingen. `GET` for den som er innlogget, gir 405.
- Parameteren i `steg4_kontekst` heter `tekst`, ikke `brevtekst`, så den ikke skygger for funksjonen `brevtekst()`.

## Spec Change Log

## Review Triage Log

Tre lag: Blind Hunter (B), Edge Case Hunter (E) og Verification Gap (V). Etter sammenslåing 17 funn: 10 rettet, 1 utsatt og 6 avvist.

| # | Funn | Kilde | Vurdering | Begrunnelse | Rute |
|---|------|-------|-----------|-------------|------|
| 1 | Utløpt økt gir `next=/resultat/brev/eksport/`, og etter innlogging kommer en `GET` som gir 405 | E, V | medium | `login_required` og `require_POST` sammen gir en blindvei. Matrisen («GET gir 405», «anonym gir Logg inn») holdes. | patch: `redirect_to_login` med `next` til steg 4 |
| 2 | Feiltekstene for `format` er Djangos egne og gjentar verdien som ble sendt | B, V | medium | Bryter AD-20 (`meldinger.py` er eneste kilde). Sjekket ved å kjøre `EksportSkjema`. | patch: `FORMAT_UKJENT` |
| 3 | «•», «*» og «—» fjernes ikke foran punktene | B, E | low | Gir doble punkttegn i filen. Rettingen er direkte. | patch |
| 4 | Ett linjeskift inne i et avsnitt blir et mykt linjeskift i Markdown («Hilsen Emma» på én linje) | B | low | Rettingen er direkte | patch: hardt linjeskift |
| 5 | Parameteren `brevtekst=` skygger for funksjonen, derav aliaset | B | low | Rettingen er direkte | patch: `tekst=` |
| 6 | Testen for å dele teksten tilbake bruker en kopi og ikke den ekte `del_opp` | V | medium | Endringer i den ene ville ikke blitt oppdaget i den andre. Funnet er allerede verifisert av laget. | patch |
| 7 | Testene for skjemaet er skjøre (rekkefølgen på attributtene, `form="` på hele siden) | B | low | Rettingen er direkte | patch |
| 8 | Kommentaren i malen er utdatert og har ujevne linjer | B | low | Kosmetisk, men rettingen er direkte | patch |
| 9 | Testplanen mangler fokus etter feil, ny nedlasting etter retting og uendret tekst | B | low | Påstanden stemmer. Den røde kanten finnes (`.felt[aria-invalid="true"]`). | patch |
| 10 | «Implementation Notes» er tom | B | low | Rettingen er direkte | patch |
| 11 | Det finnes ingen test som kjører kopieringsknappen og sjekker at den ikke sender skjemaet | V | medium | Repoet har ingen nettleser- eller JavaScript-tester. Den manuelle raden må kjøres. | defer |
| 12 | Tekst med bare punkttegn og feil format samtidig viser bare feilen for formatet | E | low | Svært sjeldent. Rettingen ville krevd en ny gren. | avvist |
| 13 | Et punkt som er brutt over to linjer, blir to punkter | E | low | Formatet er ett punkt per linje (`brevtekst` slår sammen linjene). Brukeren ser linjene i feltet. | avvist |
| 14 | Ingen Post/Redirect/Get etter feil, så adressen blir eksport | B | false | Matrisen sier at `GET` gir 405. Post/Redirect/Get ville krevd at teksten lagres i økten, og det bryter AD-10. Dette er vanlig for skjemaer i Django. | avvist |
| 15 | Avsnitt som starter med `- ` eller `# `, blir liste eller overskrift | B | false | Den låste delen av spec-en sier at Markdown-tegn ikke escapes. Det er et bevisst valg. | avvist |
| 16 | KI-logg mangler | B | false | Skrives i PR-steget | avvist |
| 17 | `steg4_kontekst` legger visning i tjenestemodulen | B | low | Det er bestemt i spec-en. Konteksten må deles mellom to apper, og `analyse` kan ikke importere `eksport`. | avvist |

## Verification

**Commands:**
- `cd app && .venv/bin/python -m pytest -q` -- alle tester grønne
- `cd app && .venv/bin/python manage.py check` -- ingen feil

**Manual checks:**
- Last ned begge svarformene i Chrome og Firefox, åpne filene og sjekk æ, ø, å, avsnittene og punktene.

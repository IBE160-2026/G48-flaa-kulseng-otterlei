# Epic 1 Context: Konto og innlogging

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Brukeren skal kunne registrere seg med e-post, passord og avkrysning for personvern, logge inn og ut, lese i Min konto hva appen lagrer og sender til KI-tjenesten, og slette hele kontoen. Epicet gir innloggingen som alle andre epics bygger på, og er grunnlaget for tilgangskontrollen: bare den som er logget inn, når sine egne data. Alt skjer i `kontoer/`. Etter Epic 1 havner brukeren i Min konto etter innlogging og registrering. Epic 2 endrer det til steget brukeren står i (`/`).

## Stories

- Story 1.1: Registrere konto
- Story 1.2: Logge inn og ut
- Story 1.3: Min konto med personverninformasjon
- Story 1.4: Slette konto

## Requirements & Constraints

- **Registrering:** e-post og passord. Passord under 8 tegn avvises, og det finnes ingen andre passordregler. En e-post som finnes fra før, også med andre store og små bokstaver, gir melding, og ingen ny konto lages. Kontoen kan ikke lages uten avkrysning for personvern. Passordet lagres bare som hash.
- **Innlogging:** feil e-post og feil passord gir nøyaktig samme melding. Sider med brukerdata krever innlogging, og etter utlogging gir tilbakeknappen ingen brukerdata.
- **Utløpt økt:** når nettleseren sender en `sessionid` som ikke lenger er gyldig, sendes brukeren til Logg inn med egen melding. Uten øktkake vises ingen melding.
- **Personvern:** personvernsiden (`/personvern/`, åpen uten innlogging) og Min konto forklarer hva som lagres (siste CV, CV-tekst, annonse og resultat, kryptert), hvor lenge (til brukeren sletter det), hva som sendes til KI (CV-tekst, annonse og valg, aldri e-post og passord), at CV-teksten sendes med navn og kontaktinformasjon som kan fjernes når den rettes, at KI-tjenesten er Claude fra Anthropic, og at alt kan slettes når som helst.
- **Sletting av konto:** krever bekreftelse. Etterpå finnes ingen data om brukeren, e-posten finnes ikke som bytes i databasefilen, og e-posten kan registreres på nytt. Slettingen må virke også når CV-en ikke kan dekrypteres.
- **Tilgang:** Min konto viser bare e-posten til den som er logget inn, aldri en annen brukers.
- **Testdekning:** automatiske tester uten nettverk for registrering (vellykket, dobbel e-post, kort passord, manglende avkrysning, passord ikke i klartekst), innlogging, lik melding ved feil, utlogging bare med `POST`, Min konto uten innlogging, utløpt økt, og alle slettetilfellene. FR-17 er blant FR-ene testene må dekke.
- **Sporbarhet:** docstringen i hver ny modul og testfil nevner FR-ene og AD-ene den realiserer.

## Technical Decisions

- **Brukermodell:** `kontoer.Bruker` finnes fra Epic 0, med e-post som brukernavn, normalisert til små bokstaver og uten mellomrom først og sist både ved registrering og innlogging. `AUTH_PASSWORD_VALIDATORS` har bare `MinimumLengthValidator(min_length=8)`. Passord hashes med Djangos standard PBKDF2.
- **Djangos egne skjemaer og views:** registrering og innlogging bruker dem. Det er det eneste unntaket fra regelen om at skriving går gjennom `tjenester.py`. Sletting av konto går gjennom `kontoer/tjenester.py`.
- **Avhengigheter:** `kontoer` importerer ingen andre apper. Views importerer aldri `ki`, `nokkelord`, `anthropic` eller `cryptography`.
- **Sletting:** logger ut, sletter øktene til brukeren og sletter `Bruker`. `CASCADE` tar `CV` → `Analyse` → `Brev`/`CVForbedring`, uten å lese de krypterte feltene. `PRAGMA secure_delete = ON` (Epic 0) gjør at e-posten overskrives i filen. Meldingen om slettet konto legges inn *etter* utloggingen, fordi utloggingen sletter økten der Django lagrer meldingene.
- **Tilgangskontroll:** `login_required` og `never_cache` på alle views med brukerdata. Data hentes alltid med `request.user`, og ingen URL har ID-er. Utlogging er en `POST`.
- **URL-er:** `/registrer/`, `/logg-inn/`, `/personvern/`, `/min-konto/` og `/min-konto/slett-konto/`, i navnerommet `kontoer` (for eksempel `kontoer:logg_ut`).
- **Maler:** personverntekst ligger én gang i maldelen `templates/kontoer/personvern.html` (ikke i `templates/felles/`, fordi bare `kontoer` bruker den), og tas inn både på personvernsiden og i Min konto. Bekreftelsessiden bruker `templates/felles/bekreftelse.html`. Ingen `|safe` på brukertekst.
- **Meldinger:** alle tekster ligger i `kjerne/meldinger.py`. Feil vises med feilkontrakten (`form.add_error`, status 200). Django-meldinger brukes bare til bekreftelser etter en omdirigering.

## UX & Interaction Patterns

- **Registrer:** feltene E-post og Passord med synlige `<label>` og `autocomplete`, avkrysningen «Jeg har lest hvordan appen behandler CV-en min» med lenke til `/personvern/`, og knappen «Registrer».
- **Feilmeldinger:** «Denne e-posten er allerede registrert.», «Passordet må ha minst 8 tegn.», «Du må krysse av for at du har lest om personvern.» og «Feil e-post eller passord.». De vises i feiloppsummeringen «Noe må rettes» og ved feltet (`aria-describedby`, `aria-invalid="true"`). Sidetittelen begynner med «Feil: » når siden har feil.
- **Utløpt økt:** «Du ble logget ut. Logg inn igjen. Det du limte inn, ble ikke lagret.»
- **Topplinjen:** for innloggede står «Min konto» (lenke) og «Logg ut» (knapp i et lite `POST`-skjema, stylet som lenke) til høyre, også på mobil, med minst 44 px trykkflate og ingen hamburgermeny. Logg ut sender til Logg inn.
- **Slett konto:** «Slett konto» er en egen handling i Min konto og går til en egen side (ikke dialogvindu): «Er du sikker? Dette kan ikke angres», med rød knapp og [Avbryt]. `GET` sletter ingenting. [Avbryt] går tilbake til Min konto. Etterpå kommer brukeren til Logg inn med «Kontoen din er slettet.».
- **Lenker mellom sidene:** Registrer og Logg inn lenker til hverandre. Testmodus-banneret står også før innlogging.

## Cross-Story Dependencies

- Hele Epic 0 må være flettet: `Bruker`, passordregelen, kjernen (meldinger, feilkontrakten, `secure_delete`), `CV`-modellen med krypterte felt, sideramma, topplinjen, feiloppsummeringen og `bekreftelse.html`.
- Story 1.1 lager maldelen `personvern.html`, som story 1.3 tar inn. Story 1.2 trenger kontoer for å logge inn.
- Story 1.4 legger «Slett konto» inn i Min konto fra story 1.3, og testen for udekrypterbar CV bruker `CV` med krypterte felt.
- Epic 2 bygger på innloggingen: story 2.2 endrer `LOGIN_REDIRECT_URL`, registreringen og appnavnet i topplinjen til `/`, og story 2.5 legger «Slett mine dokumenter» inn i Min konto med samme bekreftelsesmønster.
- Testene med to brukere for tilgangskontroll (FR-14) hører til Epic 2. Epic 1 dekker at innlogging kreves.

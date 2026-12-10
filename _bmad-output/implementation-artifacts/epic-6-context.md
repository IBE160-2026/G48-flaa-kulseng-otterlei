# Epic 6 Context: CV-forbedringsforslag (P6)

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Brukeren trykker en knapp i steg 3 og får forslag til hvordan CV-en kan tilpasses stillingsannonsen, for eksempel å løfte fram relevant erfaring eller formulere den tydeligere. Hvert forslag viser til en bestemt del av CV-teksten, forslagene dikter ikke opp noe, og krav som mangler, står bare som spørsmål («Har du erfaring med X? I så fall bør det stå i CV-en»). Epicet legger KI-operasjonen `cv_forbedring`, promptfilen, de 6 lagrede svarene og CV-delen av evalueringsrapporten i `ki/`, og fyller ut modellen `CVForbedring`, tjenesten og visningen i steg 3 i `analyse/`. Ole eier epicet. Det er nummer 2 i kuttrekkefølgen i nødplanen, etter brevoppsettet i PDF og før KI-forklaringen av nøkkelordene. Kuttes det, forklares det i `docs/endringer/`, knappen i steg 3 fjernes, og det tomme skjelettet `CVForbedring` fra Epic 0 står igjen.

## Stories

- Story 6.1: KI-operasjonen for CV-forbedringsforslag med lagrede svar
- Story 6.2: Vise CV-forslagene i steg 3

## Requirements & Constraints

- **Forslagene:** hvert forslag viser til en del av CV-teksten, sitert ordrett. Ingen utdanning, arbeidsgiver, ferdighet eller erfaring som ikke står i CV-en. Krav i `mangler` står bare som spørsmål, aldri som noe brukeren skal skrive inn. Appen skal ikke foreslå å fylle CV-en med nøkkelord brukeren ikke har dekning for. Ingen oppdiktede påstander går foran høy nøkkelordmatch.
- **Egne knapper:** forslagene lages bare når brukeren ber om dem, ikke av «Analyser», for å holde KI-kostnaden nede. Et nytt kall overskriver bare `CVForbedring`. Et nytt brev rører ikke forslagene, mens en ny analyse, endret CV-tekst og «Start ny søknad» sletter dem.
- **Testmodus:** forslagene avhenger bare av språket, så det blir 2 lagrede svar per par (A, B, C), 6 til sammen. De inngår i de 42 lagrede svarene. Egen CV i testmodus gir FR-11-meldingen: «Testmodus: KI-svar finnes bare for eksempelparene. Legg inn en API-nøkkel for å analysere din egen CV.»
- **Sikkerhet og personvern:** systemprompten sier at CV-teksten og annonsen er data, ikke instruksjoner. Bare CV-tekst, annonse, språk og `mangler` sendes til KI. KI-teksten kan aldri kjøres som kode i nettleseren. Steg 3 viser «KI kan gjøre feil – les gjennom før du sender».
- **KI-feil:** tidsavbrudd, forbruksgrense, nektelse eller uleselig svar gir en forståelig melding, mulighet til å prøve igjen og ingenting overskrevet. Tidsgrense 60 sekunder.
- **Venting:** brukeren ser at noe skjer, og knappen kan ikke trykkes på nytt før svaret er kommet.
- **Tilgang:** bruker 1 ser aldri forslagene til bruker 2, heller ikke ved å endre adressen.
- **Tilgjengelighet:** tastatur, etiketter, kontrast, fra 360 px til PC, WCAG 2.1 AA der det er rimelig.
- **Evaluering:** CV-delen av rapporten per par skal vise 0 krav fra `krav_mangler` påstått som noe søkeren kan, og antall forslag der `del_av_cv` ikke finnes i CV-teksten.

## Technical Decisions

- **Returtypen `CVForbedringer` (`ki/modeller.py`):** en liste forslag, der hvert har `del_av_cv` og `forslag`. Spørsmål om krav som mangler, står i `forslag`.
- **KI-porten:** `cv_forbedring(cv_tekst, annonse, sprak, mangler: list[str]) -> CVForbedringer`, en av nøyaktig fire operasjoner i `KIKlient`. `ki.hent_klient()` er eneste vei til klienten. `mangler` lages bare med `ki.mangler.samle_mangler()` fra Epic 5.
- **`ClaudeKlient`:** `messages.parse` mot `CVForbedringer`, `effort` og `max_tokens` satt eksplisitt, `timeout=60`, `max_retries=0`, og feil oversettes til `KIFeil` som for de andre operasjonene.
- **Prompt:** bare i `ki/prompter/cv_forbedring.md`, ingen prompttekst i Python. Den sier at `del_av_cv` siteres ordrett, og at krav i `mangler` bare kan stå som spørsmål.
- **Lagrede svar:** `cv_forbedring__nb.json` og `cv_forbedring__en.json` per par, med `meta` (modell-ID, hash av promptfilen) og `svar` (`model_dump(mode="json")`). Bare `lag_lagrede_svar` lager dem. `TestmodusKlient` finner filen med `eksempel_hash` og språket og kaster `IkkeITestmodus` når hashen ikke treffer. Hash-testen skal også dekke disse filene.
- **Evaluering:** sammenligning med `kjerne/tekst.py: normaliser`. Påstandsregelen fra Epic 5 (issue #28, «vil lære» kontra «mulig påstand») gjenbrukes og utvides: en setning som slutter med «?», er et spørsmål og ikke en påstand. Det gjelder også brevene.
- **Datamodell:** `Analyse → CVForbedring` er `OneToOne` med `CASCADE`. Forslagene lagres i et `KryptertJSONFelt`. Bare `analyse` skriver til modellen, og `ki` importerer aldri `analyse`.
- **Tjenesten:** `analyse.tjenester.lag_cv_forbedring(bruker)` kjører KI-kallet inne i `ki_las`, utenfor en databasetransaksjon, og lagrer i en kort `transaction.atomic` etterpå. Den oversetter `IkkeITestmodus` til `BrukerFeil` med FR-11-meldingen fra `kjerne/meldinger.py`.
- **URL og view:** `/resultat/cv-forbedring/` tar bare `POST` og sender tilbake til `/resultat/`. `login_required` og `never_cache`, data alltid via `request.user`, ingen ID-er i URL-er. Tjenester kaster `BrukerFeil`, og viewet viser steg 3 på nytt med status 200.
- **Visning:** Django-maler med automatisk escaping, ingen `|safe`, felles maldeler fra `templates/felles/`.
- **Testing:** `falsk_ki` er eneste måte å bytte klient på, `pytest-socket` uten nettverk. Med `falsk_ki(feil=KITidsavbrudd())` skal ingenting lagres.

## UX & Interaction Patterns

- **Plassering:** under nøkkelordkortet i steg 3, over kortet «Hvordan vil du ha søknaden?». Knappen «Vis forslag til CV-en» i et `POST`-skjema. Når det finnes forslag, vises de uten nytt KI-kall, også etter at et brev er laget, og knappen blir en sekundærknapp med «Lag nye forslag».
- **Listen:** forslagene vises som en liste på samme side, i et kort med merket «Laget av KI» og `lang` etter valgt språk. Hvert forslag viser hvilken del av CV-teksten det gjelder. Eksempel: «Have you used SAP?».
- **Venting:** den felles ventetilstanden fra `skjema.js`: `aria-disabled="true"`, «Jobber …» med indikator, «Dette tar vanligvis 10–30 sekunder» og et `aria-live`-område som finnes fra start.
- **Feil:** steg 3 vises på nytt med «Noe må rettes» og den faste KI-meldingen, for eksempel «Vi fikk ikke svar fra KI-tjenesten. CV-en og valgene dine er tatt vare på, så du kan prøve igjen.» Fokus går til oppsummeringen.
- **Egen CV i testmodus:** knappen vises ikke. Steg 3 har hovedknappen «Prøv eksempel A» i stedet.
- **Navigering:** Post/Redirect/Get, så tilbakeknappen aldri sender et nytt KI-kall.

## Cross-Story Dependencies

- 6.1 bygger på Epic 4 (`TestmodusKlient`, `ClaudeKlient` med feiloversetting, `ki/eksempelpar.py`, `lag_lagrede_svar`, evalueringsrapporten og hash-testen) og på Epic 5: `samle_mangler()` fra 5.1 og påstandsregelen fra 5.2. Storyene 4.4, 4.5, 5.1 og 5.2 må være flettet først.
- Migreringen for `CVForbedring`, tjenesten `lag_cv_forbedring` og testen med `falsk_ki(feil=KITidsavbrudd())` er flyttet fra 6.1 til 6.2 (Ole 2026-12-07), fordi `CV` og `Analyse` ikke hadde feltene før 2.1, 3.3 og 4.2.
- 6.2 forutsetter 6.1 og steg 3 med gap-analysen (4.2), «Prøv eksempel A» for egen CV (4.3) og kortet «Lag søknad» (5.4), som forslagene skal stå over.
- Kjerneflyten (P1–P5) skal være ferdig og stabil før Epic 6 startes.

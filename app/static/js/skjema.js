/*
 * Venteknapp og fokus (UX-DR29, UX-DR30, AD-12).
 *
 * Vanlig JavaScript uten byggesteg, lagt inn med defer i base.html. Appen
 * virker uten fila (UX-DR36): da sendes skjemaet som vanlig, bare uten
 * «Jobber …» og uten sperren mot dobbeltklikk.
 *
 * Venting: når et skjema sendes med en knapp som har data-ki, får knappen
 * aria-disabled="true" (ikke disabled, så den beholder fokus og verdien
 * sendes med), teksten «Jobber …» med en indikator, og statusen skrives i
 * aria-live-området #statusmelding. Nye innsendinger av skjemaet stoppes.
 * Skjemaer med data-en-gang (bekreftelsen før sletting) stoppes også ved
 * ny innsending, men uten «Jobber …».
 *
 * Fokus: når siden lastes, får feiloppsummeringen fokus hvis den finnes.
 * Ellers får h1 fokus, men bare på stegsider (<main data-steg>) og bare når
 * adressen ikke har et #-fragment. Andre sider beholder vanlig fokus, så
 * testmodus-banneret og «Hopp til innhold» kommer først.
 */
(function () {
  "use strict";

  // \u2026 er «…» og \u2013 er «–». Skrevet som kode, så teksten blir riktig
  // uansett hvilken tegnkoding nettleseren leser fila med.
  var JOBBER = "Jobber \u2026";
  var STATUS = "Jobber \u2026 Dette tar vanligvis 10\u201330 sekunder.";

  function skrivStatus(tekst) {
    var omrade = document.getElementById("statusmelding");
    if (omrade) {
      omrade.textContent = tekst;
    }
  }

  function visOpptatt(knapp) {
    knapp.setAttribute("data-ki-tekst", knapp.textContent);
    knapp.setAttribute("aria-disabled", "true");

    var indikator = document.createElement("span");
    indikator.className = "indikator";
    indikator.setAttribute("aria-hidden", "true");

    knapp.textContent = "";
    knapp.appendChild(indikator);
    knapp.appendChild(document.createTextNode(JOBBER));
    skrivStatus(STATUS);
  }

  function nullstill(knapp) {
    if (knapp.hasAttribute("data-ki-tekst")) {
      knapp.textContent = knapp.getAttribute("data-ki-tekst");
      knapp.removeAttribute("data-ki-tekst");
    }
    knapp.removeAttribute("aria-disabled");
  }

  document.addEventListener("submit", function (hendelse) {
    // En annen handler har stoppet innsendingen: knappen skal ikke bli opptatt.
    if (hendelse.defaultPrevented) {
      return;
    }

    var skjema = hendelse.target;
    var kiKnapp = skjema.querySelector("[data-ki]");
    if (!kiKnapp) {
      // Skjemaer som bare kan sendes én gang, som bekreftelsen før sletting.
      if (skjema.hasAttribute("data-en-gang")) {
        if (skjema.hasAttribute("data-sendes")) {
          hendelse.preventDefault();
        } else {
          skjema.setAttribute("data-sendes", "");
        }
      }
      return;
    }

    // Skjemaet er allerede sendt: stopp nye trykk og Enter.
    if (skjema.hasAttribute("data-sendes")) {
      hendelse.preventDefault();
      return;
    }

    var knapp = hendelse.submitter || kiKnapp;
    if (!knapp.hasAttribute("data-ki")) {
      return;
    }

    skjema.setAttribute("data-sendes", "");
    visOpptatt(knapp);
  });

  // Tilbakeknappen i nettleseren kan vise siden fra hurtigbufferen med
  // knappen fortsatt opptatt. Da settes den tilbake.
  window.addEventListener("pageshow", function (hendelse) {
    if (!hendelse.persisted) {
      return;
    }
    var skjemaer = document.querySelectorAll("form[data-sendes]");
    for (var i = 0; i < skjemaer.length; i++) {
      skjemaer[i].removeAttribute("data-sendes");
    }
    var knapper = document.querySelectorAll("[data-ki][aria-disabled]");
    for (var j = 0; j < knapper.length; j++) {
      nullstill(knapper[j]);
    }
    skrivStatus("");
  });

  function settFokus() {
    var mal = document.querySelector(".feiloppsummering");
    if (!mal && document.querySelector("main[data-steg]") && !window.location.hash) {
      mal = document.querySelector("h1");
    }
    if (!mal) {
      return;
    }
    if (!mal.hasAttribute("tabindex")) {
      mal.setAttribute("tabindex", "-1");
    }
    mal.focus();
  }

  // Med defer kjøres fila når HTML-en er lest, så elementene finnes.
  settFokus();
})();

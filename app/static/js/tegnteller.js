/*
 * Tegnteller under tekstfelt (UX-DR12, UX-DR36, story 3.2).
 *
 * Vanlig JavaScript uten byggesteg. Malen lager et skjult <p> med
 * data-teller-for (id-en til tekstfeltet) og data-maks (grensen fra
 * kjerne/grenser.py). Skriptet viser det og skriver «1 234 / 15 000 tegn»
 * hver gang teksten endres. Uten JavaScript er telleren skjult, og skjemaet
 * virker likevel.
 *
 * Telleren teller value.length, som nettleseren også gjør for maxlength.
 * Tjeneren sjekker grensen uansett, etter at mellomrom først og sist er
 * fjernet (analyse/forms.py). Telleren har ikke aria-live, så skjermlesere
 * ikke leser opp hvert tastetrykk.
 */
(function () {
  "use strict";

  // \u00a0 er hardt mellomrom, så tallet ikke deles over to linjer.
  function medTusenskille(tall) {
    return String(tall).replace(/\B(?=(\d{3})+(?!\d))/g, "\u00a0");
  }

  function koble(teller) {
    var felt = document.getElementById(teller.getAttribute("data-teller-for"));
    var maks = parseInt(teller.getAttribute("data-maks"), 10);
    if (!felt || isNaN(maks)) {
      return;
    }

    function oppdater() {
      teller.textContent =
        medTusenskille(felt.value.length) + " / " + medTusenskille(maks) + " tegn";
    }

    felt.addEventListener("input", oppdater);
    oppdater();
    teller.hidden = false;
  }

  var tellere = document.querySelectorAll("[data-teller-for]");
  for (var i = 0; i < tellere.length; i++) {
    koble(tellere[i]);
  }
})();

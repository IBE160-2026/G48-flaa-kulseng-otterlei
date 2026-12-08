/*
 * Kopier teksten (FR-22, UX-DR22, story 7.1).
 *
 * Vanlig JavaScript uten byggesteg og uten CDN (AD-15). Lastes med defer bare
 * på sider som trenger det (steg 4, {% block skript %} i base.html). Uten fila
 * finnes ingen knapp, og teksten kan markeres og kopieres som vanlig.
 *
 * Hvert tekstfelt med data-kopier får knappen «Kopier teksten» rett under
 * seg. Attributtene på feltet:
 * - data-kopier: id-en til aria-live-området som viser statusen. Området
 *   finnes i HTML-en fra start, så skjermlesere leser endringene.
 * - data-kopier-knapp, data-kopier-ok og data-kopier-markert: tekstene, som
 *   kommer fra kjerne/meldinger.py gjennom malen.
 *
 * Knappen kopierer feltets value, altså teksten med endringene brukeren har
 * gjort. Lykkes det, står «Kopiert!» i 3 sekunder. Nekter nettleseren tilgang
 * til utklippstavlen, eller mangler navigator.clipboard (for eksempel utenfor
 * localhost og https), markeres teksten i feltet, og statusen sier at den kan
 * kopieres med Ctrl+C (Cmd+C på Mac). Den meldingen står til neste trykk.
 */
(function () {
  "use strict";

  var VARIGHET_MS = 3000;

  function leggInnKnapp(felt) {
    var status = document.getElementById(felt.getAttribute("data-kopier"));
    var knappTekst = felt.getAttribute("data-kopier-knapp");
    var okTekst = felt.getAttribute("data-kopier-ok");
    var markertTekst = felt.getAttribute("data-kopier-markert");
    if (!status || !knappTekst || !okTekst || !markertTekst) {
      return;
    }

    var tidtaker = null;
    var skrivTidtaker = null;

    function skriv(tekst) {
      // Begge tidtakerne stoppes, så en eldre melding aldri skriver over en nyere.
      window.clearTimeout(tidtaker);
      window.clearTimeout(skrivTidtaker);
      tidtaker = null;
      // Tøm først, så skjermlesere leser «Kopiert!» også ved trykk nummer to.
      status.textContent = "";
      skrivTidtaker = window.setTimeout(function () {
        status.textContent = tekst;
      }, 50);
    }

    function kopiert() {
      skriv(okTekst);
      tidtaker = window.setTimeout(function () {
        status.textContent = "";
        tidtaker = null;
      }, VARIGHET_MS + 50);
    }

    function markerTeksten() {
      felt.focus();
      felt.select();
      // select() markerer ikke alltid i Safari på iOS.
      felt.setSelectionRange(0, felt.value.length);
      skriv(markertTekst);
    }

    var rad = document.createElement("div");
    rad.className = "kopier-rad";
    var knapp = document.createElement("button");
    knapp.type = "button";
    knapp.className = "knapp knapp--hoved";
    knapp.textContent = knappTekst;
    rad.appendChild(knapp);
    felt.parentNode.insertBefore(rad, felt.nextSibling);

    knapp.addEventListener("click", function () {
      if (!navigator.clipboard || !navigator.clipboard.writeText) {
        markerTeksten();
        return;
      }
      navigator.clipboard.writeText(felt.value).then(kopiert, markerTeksten);
    });
  }

  // Med defer kjøres fila når HTML-en er lest, så feltene finnes.
  var felter = document.querySelectorAll("textarea[data-kopier]");
  for (var i = 0; i < felter.length; i++) {
    leggInnKnapp(felter[i]);
  }
})();

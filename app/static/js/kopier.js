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
 *
 * Skjermleser (issue #142, UX-DR22):
 * - Annethvert trykk får teksten et hardt mellomrom (\u00a0) på slutten. Det
 *   synes ikke, men gjør teksten ulik den forrige, så VoiceOver leser
 *   «Kopiert!» også ved andre trykk rett etter.
 * - Meldingen om Ctrl+C skrives etter at fokus er flyttet til feltet, med
 *   aria-live="assertive", så skjermleseren avbryter opplesningen av brevet og
 *   leser meldingen. «Kopiert!» skrives med aria-live="polite" som før. Malen
 *   har polite fra start.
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
    var hardtMellomrom = false;

    function skriv(tekst, aria) {
      // Begge tidtakerne stoppes, så en eldre melding aldri skriver over en nyere.
      window.clearTimeout(tidtaker);
      window.clearTimeout(skrivTidtaker);
      tidtaker = null;
      // aria-live settes før teksten endres, så skjermleseren bruker riktig nivå.
      status.setAttribute("aria-live", aria);
      // Tøm først, så skjermlesere leser «Kopiert!» også ved trykk nummer to.
      status.textContent = "";
      skrivTidtaker = window.setTimeout(function () {
        // Vekselvis med og uten hardt mellomrom, så teksten er ulik den forrige
        // og aldri vokser (issue #142). Byttes først når teksten faktisk skrives,
        // så en skriving som stoppes, ikke gjør to tekster like.
        hardtMellomrom = !hardtMellomrom;
        var ny = hardtMellomrom ? tekst + "\u00a0" : tekst;
        status.textContent = ny;
      }, 50);
    }

    function kopiert() {
      skriv(okTekst, "polite");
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
      // Skrives etter at fokus er flyttet, og avbryter opplesningen av feltet.
      skriv(markertTekst, "assertive");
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

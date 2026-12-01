// Scan-Büste: ein Foto wird von einer leuchtenden Scankante in den Weihnachts-KI-Agenten
// verwandelt und wieder zurück. Leichte eigene Fassung (kein WebGL): zwei Bilder übereinander,
// Freilegen per clip-path, Eiskristall-Gitter als einmal gezeichnetes Canvas, das eine
// CSS-Maske an der Scankante sichtbar macht. Pro Bild setzt das Skript nur CSS-Variablen.
//
// Ablauf: Ein voller Durchlauf = Foto -> Agent -> Foto. Er läuft mit dem Scrollen mit,
// solange die Büste sichtbar ist, und im Leerlauf alle ~5 s von selbst. Nach jedem vollen
// Durchlauf kommt zufällig die nächste Person und Ansicht (nie dieselbe Person zweimal
// hintereinander). Personen, Ansichten, Agentenbilder und Visierwerte: bueste-konfig.js
// (window.SCAN_BUESTE), muss vor diesem Skript geladen sein.
// Mit prefers-reduced-motion läuft nichts: Foto und Agent blenden langsam über.
(function () {
  "use strict";

  var DURCHLAUF_MS = 4400;   // voller Durchlauf im Leerlauf
  var PAUSE_MS = 5000;       // Ruhe zwischen zwei Durchläufen
  var SCROLL_WEG = 1500;     // so viele Pixel Scrollen ergeben einen vollen Durchlauf
  var SCROLL_RUHE_MS = 900;  // danach läuft ein angefangener Durchlauf von selbst zu Ende
  var HIN = 0.44, ZURUECK = 0.56; // Phasen: 0..HIN Foto->Agent, bis ZURUECK Agent, danach Agent->Foto
  var UEBERBLENDEN_MS = 6000; // nur bei reduzierter Bewegung

  function weich(t) { return t * t * (3 - 2 * t); }

  // fester Zufall, damit das Gitter bei jedem Zeichnen gleich aussieht
  function zufall(saat) {
    return function () {
      saat = (saat * 1664525 + 1013904223) % 4294967296;
      return saat / 4294967296;
    };
  }

  function flocke(ctx, x, y, r, aeste) {
    for (var i = 0; i < 6; i++) {
      var w = (Math.PI / 3) * i + Math.PI / 6;
      var c = Math.cos(w), s = Math.sin(w);
      ctx.moveTo(x, y);
      ctx.lineTo(x + c * r, y + s * r);
      if (!aeste) continue;
      for (var k = 0; k < 2; k++) {
        var d = r * (0.45 + 0.28 * k), l = r * (0.34 - 0.1 * k);
        var px = x + c * d, py = y + s * d;
        ctx.moveTo(px, py);
        ctx.lineTo(px + Math.cos(w + Math.PI / 3) * l, py + Math.sin(w + Math.PI / 3) * l);
        ctx.moveTo(px, py);
        ctx.lineTo(px + Math.cos(w - Math.PI / 3) * l, py + Math.sin(w - Math.PI / 3) * l);
      }
    }
  }

  // Dreiecksgitter aus Eiskristallen: Knoten leicht versetzt, Kanten zu den Nachbarn,
  // auf den Knoten kleine und einige große sechsarmige Flocken.
  function zeichneGitter(canvas, spalten, saat, staerke) {
    var b = canvas.clientWidth, h = canvas.clientHeight;
    if (!b || !h) return false;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(b * dpr);
    canvas.height = Math.round(h * dpr);
    var ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, b, h);
    var z = zufall(saat);
    var a = b / spalten, zh = a * 0.866;
    var zeilen = Math.ceil(h / zh) + 2, punkte = [];
    for (var j = 0; j < zeilen; j++) {
      punkte.push([]);
      for (var i = 0; i < spalten + 2; i++) {
        punkte[j].push({
          x: (i - 0.5 + (j % 2 ? 0.5 : 0)) * a + (z() - 0.5) * a * 0.3,
          y: (j - 0.5) * zh + (z() - 0.5) * a * 0.3,
          gross: z() < 0.16
        });
      }
    }
    ctx.lineCap = "round";
    ctx.shadowColor = "rgba(120, 215, 255, .9)";
    ctx.shadowBlur = 5;
    // Kanten
    ctx.beginPath();
    for (j = 0; j < zeilen; j++) {
      for (i = 0; i < spalten + 2; i++) {
        var p = punkte[j][i];
        var rechts = punkte[j][i + 1];
        var unten = punkte[j + 1];
        var nachbarn = [rechts, unten && unten[i + (j % 2 ? 1 : 0)], unten && unten[i + (j % 2 ? 0 : -1)]];
        for (var n = 0; n < 3; n++) {
          if (nachbarn[n] && z() < 0.82) { ctx.moveTo(p.x, p.y); ctx.lineTo(nachbarn[n].x, nachbarn[n].y); }
        }
      }
    }
    ctx.strokeStyle = "rgba(190, 236, 255, " + 0.42 * staerke + ")";
    ctx.lineWidth = 0.7;
    ctx.stroke();
    // Flocken
    ctx.beginPath();
    for (j = 0; j < zeilen; j++) {
      for (i = 0; i < spalten + 2; i++) {
        p = punkte[j][i];
        flocke(ctx, p.x, p.y, p.gross ? a * 0.36 : a * 0.13, p.gross);
      }
    }
    ctx.strokeStyle = "rgba(232, 250, 255, " + 0.95 * staerke + ")";
    ctx.lineWidth = 1;
    ctx.stroke();
    return true;
  }

  // Visier: dasselbe Gitter, dichter, auf eine weich auslaufende Ellipse begrenzt
  function zeichneVisier(canvas, visier) {
    if (!zeichneGitter(canvas, 10, 42, 0.8)) return false;
    var b = canvas.clientWidth, h = canvas.clientHeight;
    var ctx = canvas.getContext("2d");
    ctx.shadowBlur = 0;
    ctx.globalCompositeOperation = "destination-in";
    ctx.save();
    ctx.translate(visier[0] * b, visier[1] * h);
    ctx.scale(visier[2] * b, visier[3] * h);
    var g = ctx.createRadialGradient(0, 0, 0, 0, 0, 1);
    g.addColorStop(0, "rgba(0,0,0,1)");
    g.addColorStop(0.72, "rgba(0,0,0,.95)");
    g.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(0, 0, 1, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
    ctx.globalCompositeOperation = "source-over";
    return true;
  }

  function starte(el) {
    var K = window.SCAN_BUESTE;
    if (!K || !K.personen || !K.personen.length) return;
    var slots = Array.prototype.slice.call(el.querySelectorAll(".bueste-foto"));
    var agentBild = el.querySelector(".bueste-agentbild");
    var gitter = el.querySelector(".bueste-gitter");
    var visierCanvas = el.querySelector(".bueste-visier");
    var ruhig = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var wahl = null, slot = 0, agentSchluessel = "", bereit = false, geladen = false, auftrag = 0;
    var phase = 0, modus = "ruhe", sichtbar = false, gehalten = false;
    var raf = 0, timer = 0, scrollTimer = 0, zuletzt = 0, letztesY = 0, gezeichnet = false;

    function ansichtenVon(p) { return Object.keys(p.ansichten); }
    function zufaellig(liste) { return liste[Math.floor(Math.random() * liste.length)]; }

    // Zufällige nächste Person und Ansicht; nie dieselbe Person zweimal hintereinander.
    // Gibt es nur eine Person, wechselt wenigstens die Ansicht, wenn sie mehrere hat.
    function waehle() {
      var personen = K.personen;
      if (wahl && personen.length > 1) personen = personen.filter(function (p) { return p.id !== wahl.person.id; });
      var person = zufaellig(personen);
      var ansichten = ansichtenVon(person);
      if (wahl && K.personen.length === 1 && ansichten.length > 1) {
        ansichten = ansichten.filter(function (a) { return a !== wahl.ansicht; });
      }
      return { person: person, ansicht: zufaellig(ansichten) };
    }

    function laden(src) {
      return new Promise(function (fertig) {
        var bild = new Image();
        bild.onload = bild.onerror = function () { fertig(); };
        bild.src = src;
      });
    }

    function visierVon(schluessel) { return (K.agenten[schluessel] || {}).visier || [0.5, 0.42, 0.2, 0.21]; }

    // Foto und Agentenbild der Wahl laden, dann erst zeigen (kein leerer Rahmen beim Wechsel).
    // Der Agent ist beim Wechsel verdeckt (Phase 0), sein Bild kann also hart getauscht werden.
    function zeige(neu) {
      var nr = ++auftrag;
      var agent = K.agenten[neu.ansicht] || K.agenten.frontal;
      var foto = K.ordner + neu.person.ansichten[neu.ansicht];
      var agentSrc = K.ordner + agent.bild;
      bereit = false;
      wahl = neu;
      return Promise.all([laden(foto), laden(agentSrc)]).then(function () {
        if (nr !== auftrag) return;
        slot = 1 - slot;
        slots[slot].src = foto;
        slots[slot].classList.add("aktiv");
        slots[1 - slot].classList.remove("aktiv");
        if (agentBild.getAttribute("src") !== agentSrc) agentBild.src = agentSrc;
        var a = agent.ausschnitt || {};
        agentBild.style.setProperty("transform", "translate(" + (a.x || 0) + "%, " + (a.y || 0) + "%) scale(" + (a.massstab || 1) + ")");
        if (agentSchluessel !== neu.ansicht) {
          agentSchluessel = neu.ansicht;
          if (gezeichnet) zeichneVisier(visierCanvas, visierVon(agentSchluessel));
        }
        el.setAttribute("data-person", neu.person.id);
        el.setAttribute("data-ansicht", neu.ansicht);
        bereit = true;
        geladen = true;
      });
    }

    // Phase 0..1 in CSS-Variablen übersetzen
    function male() {
      var oben = 0, unten = 1, linie = 0, kante = 0, zustand = "foto";
      if (phase > 0 && phase < HIN) {
        linie = weich(phase / HIN); unten = 1 - linie; zustand = "scan";
      } else if (phase >= HIN && phase <= ZURUECK) {
        unten = 0; zustand = "agent";
      } else if (phase > ZURUECK && phase < 1) {
        linie = weich((phase - ZURUECK) / (1 - ZURUECK)); oben = linie; unten = 0; zustand = "scan";
      }
      if (zustand === "scan") kante = Math.min(1, linie * 9, (1 - linie) * 9);
      el.style.setProperty("--oben", (oben * 100).toFixed(2) + "%");
      el.style.setProperty("--unten", (unten * 100).toFixed(2) + "%");
      el.style.setProperty("--scan", (linie * 100).toFixed(2) + "%");
      el.style.setProperty("--kante", kante.toFixed(3));
      el.setAttribute("data-zustand", zustand);
    }

    function zeichne() {
      var ok = zeichneGitter(gitter, 8, 7, 1);
      ok = zeichneVisier(visierCanvas, visierVon(agentSchluessel)) && ok;
      gezeichnet = ok;
    }

    function abschluss() {
      phase = 0;
      modus = "ruhe";
      male();
      zeige(waehle());
      planeLauf(PAUSE_MS);
    }

    function planeLauf(ms) {
      clearTimeout(timer);
      if (!sichtbar || gehalten || ruhig) return;
      timer = setTimeout(function () {
        if (!bereit) { planeLauf(300); return; } // Bilder der nächsten Wahl noch unterwegs
        modus = "auto"; laufe();
      }, ms);
    }

    function laufe() {
      cancelAnimationFrame(raf);
      zuletzt = 0;
      raf = requestAnimationFrame(schritt);
    }

    function schritt(jetzt) {
      if (!sichtbar || gehalten || modus !== "auto") return;
      var dt = zuletzt ? Math.min(jetzt - zuletzt, 100) : 16;
      zuletzt = jetzt;
      phase += dt / DURCHLAUF_MS;
      if (phase >= 1) { abschluss(); return; }
      male();
      raf = requestAnimationFrame(schritt);
    }

    function beimScrollen() {
      // Lage der Büste im Fenster statt scrollY: gilt auch, wenn ein innerer Bereich scrollt
      var y = el.getBoundingClientRect().top, weg = Math.abs(y - letztesY);
      letztesY = y;
      if (!sichtbar || gehalten || ruhig || !weg || !bereit) return;
      clearTimeout(timer);
      cancelAnimationFrame(raf);
      modus = "scroll";
      phase += weg / SCROLL_WEG;
      if (phase >= 1) { phase = 0; zeige(waehle()); }
      male();
      clearTimeout(scrollTimer);
      scrollTimer = setTimeout(function () {
        if (phase > 0) { modus = "auto"; laufe(); } else { modus = "ruhe"; planeLauf(PAUSE_MS); }
      }, SCROLL_RUHE_MS);
    }

    // Reduzierte Bewegung: Foto <-> Agent langsam überblenden, Wechsel der Person beim Foto
    function ueberblenden() {
      clearTimeout(timer);
      if (!sichtbar || gehalten) return;
      timer = setTimeout(function () {
        var zeigtAgent = el.classList.toggle("zeigt-agent");
        el.setAttribute("data-zustand", zeigtAgent ? "agent" : "foto");
        // erst wechseln, wenn der Agent ganz ausgeblendet ist
        if (!zeigtAgent) setTimeout(function () { if (!gehalten) zeige(waehle()); }, 2600);
        ueberblenden();
      }, UEBERBLENDEN_MS);
    }

    function anhalten() {
      cancelAnimationFrame(raf);
      clearTimeout(timer);
      clearTimeout(scrollTimer);
    }

    function sichtbarkeit(ist) {
      sichtbar = ist && !document.hidden;
      el.classList.toggle("sichtbar", sichtbar);
      anhalten();
      if (!sichtbar) return;
      if (!geladen && !auftrag) zeige(wahl); // Bilder erst holen, wenn die Büste in den Blick kommt
      if (!gezeichnet) zeichne();
      letztesY = el.getBoundingClientRect().top;
      if (ruhig) { ueberblenden(); return; }
      if (phase > 0) { modus = "auto"; laufe(); } else { planeLauf(1400); }
    }

    if (ruhig) el.classList.add("ruhig");
    wahl = waehle();
    agentSchluessel = wahl.ansicht;
    male();

    var imBild = false;
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (e) {
        imBild = e[e.length - 1].isIntersecting;
        sichtbarkeit(imBild);
      }, { threshold: 0.25 }).observe(el);
    } else {
      imBild = true; sichtbarkeit(true);
    }
    document.addEventListener("visibilitychange", function () { sichtbarkeit(imBild); });
    document.addEventListener("scroll", beimScrollen, { passive: true, capture: true });
    if ("ResizeObserver" in window) {
      var groesse = 0;
      new ResizeObserver(function () {
        var b = gitter.clientWidth;
        if (b && b !== groesse) { groesse = b; if (sichtbar || gezeichnet) zeichne(); }
      }).observe(gitter);
    }

    // Für Sichtprüfung und Tests: festen Zustand zeigen bzw. wieder laufen lassen.
    // halte(phase, personId, ansicht) liefert ein Promise, das nach dem Laden der Bilder erfüllt ist.
    el.scanBueste = {
      halte: function (p, personId, ansicht) {
        gehalten = true;
        anhalten();
        el.classList.remove("zeigt-agent");
        if (!gezeichnet) zeichne();
        phase = Math.max(0, Math.min(1, p));
        function fertig() {
          if (ruhig) {
            el.classList.toggle("zeigt-agent", phase >= HIN && phase <= ZURUECK);
            el.setAttribute("data-zustand", el.classList.contains("zeigt-agent") ? "agent" : "foto");
          } else {
            male();
          }
        }
        var person = personId ? K.personen.filter(function (x) { return x.id === personId; })[0] : wahl.person;
        var neu = { person: person, ansicht: ansicht || (personId ? ansichtenVon(person)[0] : wahl.ansicht) };
        if (geladen && neu.person === wahl.person && neu.ansicht === wahl.ansicht) { fertig(); return Promise.resolve(); }
        return zeige(neu).then(fertig);
      },
      weiter: function () { gehalten = false; sichtbarkeit(imBild); },
      stand: function () {
        return { phase: phase, person: wahl.person.id, ansicht: wahl.ansicht, modus: modus, sichtbar: sichtbar, ruhig: ruhig, bereit: bereit };
      }
    };
  }

  function alle() {
    Array.prototype.forEach.call(document.querySelectorAll("[data-scan-bueste]"), starte);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", alle);
  else alle();
})();

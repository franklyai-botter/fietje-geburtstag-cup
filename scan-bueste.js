// Scan-Büste: eine freigestellte Figur (Foto) wird von einer leuchtenden Scankante in den
// Weihnachts-KI-Agenten verwandelt und wieder zurück. Leichte eigene Fassung (kein WebGL):
// zwei freigestellte Bilder übereinander, Freilegen per clip-path, Eiskristall-Gitter als
// einmal gezeichnetes Canvas, das eine CSS-Maske an der Scankante sichtbar macht. Kante und
// Kristalle sind auf den Umriss der Figur maskiert. Pro Bild setzt das Skript nur CSS-Variablen.
//
// Ablauf: Ein voller Durchlauf = Foto -> Agent -> Foto. Die Büste ist am Fenster fixiert;
// jedes Scrollen der Seite (hinauf oder hinunter) schiebt die Scankante um den Scrollweg
// weiter, im Leerlauf läuft alle ~5 s ein Durchlauf von selbst. Nach jedem vollen Durchlauf
// kommt zufällig die nächste Person und Ansicht (nie dieselbe Person zweimal hintereinander).
// Personen, Ansichten, Agentenbilder und Visiermasken: bueste-konfig.js (window.SCAN_BUESTE),
// muss vor diesem Skript geladen sein. Wo neben dem Inhalt kein freier Rand ist
// (--bueste-modus: gast), schaut die Büste nur beim Scrollen halb herein und steht am
// Seitenende ganz da. Mit prefers-reduced-motion läuft nichts: Foto und Agent blenden über.
(function () {
  "use strict";

  var DURCHLAUF_MS = 4400;   // voller Durchlauf im Leerlauf
  var PAUSE_MS = 5000;       // Ruhe zwischen zwei Durchläufen
  var SCROLL_WEG = 1300;     // so viele Pixel Scrollen ergeben einen vollen Durchlauf
  var SCROLL_RUHE_MS = 1100; // danach läuft ein angefangener Durchlauf von selbst zu Ende (oder die Büste gleitet hinaus)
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

  // Visier: dasselbe Gitter, dichter, begrenzt auf das Visier des Agentenbilds. `visier` ist
  // ein geladenes Maskenbild (Alpha = Visier) oder [cx, cy, rx, ry] für eine weiche Ellipse.
  function zeichneVisier(canvas, visier) {
    if (!zeichneGitter(canvas, 10, 42, 0.8)) return false;
    var b = canvas.clientWidth, h = canvas.clientHeight;
    var ctx = canvas.getContext("2d");
    ctx.shadowBlur = 0;
    ctx.globalCompositeOperation = "destination-in";
    if (visier && visier.width) {
      ctx.drawImage(visier, 0, 0, b, h);
    } else {
      var v = visier || [0.5, 0.42, 0.2, 0.21];
      ctx.save();
      ctx.translate(v[0] * b, v[1] * h);
      ctx.scale(v[2] * b, v[3] * h);
      var g = ctx.createRadialGradient(0, 0, 0, 0, 0, 1);
      g.addColorStop(0, "rgba(0,0,0,1)");
      g.addColorStop(0.72, "rgba(0,0,0,.95)");
      g.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(0, 0, 1, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
    ctx.globalCompositeOperation = "source-over";
    return true;
  }

  function starte(el) {
    var K = window.SCAN_BUESTE;
    if (!K || !K.personen || !K.personen.length) return;
    var slots = Array.prototype.slice.call(el.querySelectorAll(".bueste-foto"));
    var agentBild = el.querySelector(".bueste-agentbild");
    var licht = el.querySelector(".bueste-licht");
    var gitter = el.querySelector(".bueste-gitter");
    var visierCanvas = el.querySelector(".bueste-visier");
    var ruhig = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var wahl = null, slot = 0, agentSchluessel = "", visierMaske = null;
    var bereit = false, geladen = false, auftrag = 0, gast = false;
    var phase = 0, modus = "ruhe", sichtbar = false, gehalten = false;
    var raf = 0, timer = 0, scrollTimer = 0, zuletzt = 0, gezeichnet = false;
    var lagen = new WeakMap(); // letzte Scrolllage je scrollendem Element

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
        bild.onload = function () { fertig(bild); };
        bild.onerror = function () { fertig(null); };
        bild.src = src;
      });
    }

    // Foto und Agentenbild der Wahl laden, dann erst zeigen (kein leeres Feld beim Wechsel).
    // Der Agent ist beim Wechsel verdeckt (Phase 0), sein Bild kann also hart getauscht werden.
    function zeige(neu) {
      var nr = ++auftrag;
      var agent = K.agenten[neu.ansicht] || K.agenten.frontal;
      var foto = K.ordner + neu.person.ansichten[neu.ansicht];
      var agentSrc = K.ordner + agent.bild;
      var maske = typeof agent.visier === "string" ? laden(K.ordner + agent.visier) : Promise.resolve(agent.visier);
      bereit = false;
      wahl = neu;
      return Promise.all([laden(foto), laden(agentSrc), maske]).then(function (teile) {
        if (nr !== auftrag) return;
        slot = 1 - slot;
        slots[slot].src = foto;
        slots[slot].classList.add("aktiv");
        slots[1 - slot].classList.remove("aktiv");
        if (agentBild.getAttribute("src") !== agentSrc) agentBild.src = agentSrc;
        var a = agent.ausschnitt || {};
        agentBild.style.setProperty("transform", "translate(" + (a.x || 0) + "%, " + (a.y || 0) + "%) scale(" + (a.massstab || 1) + ")");
        // Kante und Eiskristalle nur über der Figur: Maske = Umriss von Foto und Agent zusammen
        var umriss = 'url("' + foto + '"), url("' + agentSrc + '")';
        licht.style.setProperty("-webkit-mask-image", umriss);
        licht.style.setProperty("mask-image", umriss);
        visierMaske = teile[2];
        agentSchluessel = neu.ansicht;
        if (gezeichnet) zeichneVisier(visierCanvas, visierMaske);
        el.setAttribute("data-person", neu.person.id);
        el.setAttribute("data-ansicht", neu.ansicht);
        bereit = true;
        geladen = true;
      });
    }

    // Phase 0..1 in CSS-Variablen übersetzen. Über der Kante steht im Hinweg der Agent, im
    // Rückweg das Foto; das jeweils andere Bild ist dort weggeschnitten (beide sind freigestellt).
    function male() {
      var oben = 0, unten = 1, fOben = 0, fUnten = 0, linie = 0, kante = 0, zustand = "foto";
      if (phase > 0 && phase < HIN) {
        linie = weich(phase / HIN); unten = 1 - linie; fOben = linie; zustand = "scan";
      } else if (phase >= HIN && phase <= ZURUECK) {
        unten = 0; fOben = 1; zustand = "agent";
      } else if (phase > ZURUECK && phase < 1) {
        linie = weich((phase - ZURUECK) / (1 - ZURUECK)); oben = linie; unten = 0; fUnten = 1 - linie; zustand = "scan";
      }
      if (zustand === "scan") kante = Math.min(1, linie * 9, (1 - linie) * 9);
      el.style.setProperty("--oben", (oben * 100).toFixed(2) + "%");
      el.style.setProperty("--unten", (unten * 100).toFixed(2) + "%");
      el.style.setProperty("--f-oben", (fOben * 100).toFixed(2) + "%");
      el.style.setProperty("--f-unten", (fUnten * 100).toFixed(2) + "%");
      el.style.setProperty("--scan", (linie * 100).toFixed(2) + "%");
      el.style.setProperty("--kante", kante.toFixed(3));
      el.setAttribute("data-zustand", zustand);
    }

    function zeichne() {
      var ok = zeichneGitter(gitter, 8, 7, 1);
      ok = zeichneVisier(visierCanvas, visierMaske) && ok;
      gezeichnet = ok;
    }

    // Zwei Arten zu stehen, per CSS-Variable --bueste-modus (Breite des freien Rands):
    // "rand" = steht dauerhaft im freien Seitenrand; "gast" = kein Platz neben dem Inhalt,
    // die Büste schaut nur beim Scrollen halb herein und steht am Seitenende ganz da.
    function amEnde() {
      var s = document.scrollingElement || document.documentElement;
      return s.scrollTop + window.innerHeight >= s.scrollHeight - 90;
    }
    function lage() {
      gast = window.getComputedStyle(el).getPropertyValue("--bueste-modus").trim() === "gast";
      if (!gast) { el.classList.remove("herein"); el.classList.remove("ganz"); return; }
      el.classList.toggle("ganz", amEnde());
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

    // Jedes Scrollen der Seite (hinauf oder hinunter) schiebt den Scan um den Scrollweg weiter.
    function beimScrollen(e) {
      var ziel = e.target === document ? (document.scrollingElement || document.documentElement) : e.target;
      if (!ziel || ziel.nodeType !== 1) return;
      var y = ziel.scrollTop, alt = lagen.get(ziel);
      lagen.set(ziel, y);
      if (alt === undefined) return;
      var weg = Math.abs(y - alt);
      if (!weg || gehalten || !el.offsetWidth) return; // offsetWidth 0 = ausgeblendet (Dialog offen)
      if (gast) el.classList.toggle("ganz", amEnde());
      if (ruhig) return;
      if (gast) el.classList.add("herein");
      if (!geladen && !auftrag) zeige(wahl);
      clearTimeout(scrollTimer);
      scrollTimer = setTimeout(nachScrollen, SCROLL_RUHE_MS);
      if (!bereit) return;
      clearTimeout(timer);
      cancelAnimationFrame(raf);
      modus = "scroll";
      phase += weg / SCROLL_WEG;
      if (phase >= 1) { phase = 0; zeige(waehle()); }
      male();
    }

    function nachScrollen() {
      if (gast && !amEnde()) {
        // nichts verdecken, sobald die Seite ruht: wieder hinausgleiten, Stand des Scans bleibt
        el.classList.remove("herein");
        modus = "ruhe";
        return;
      }
      if (phase > 0) { modus = "auto"; laufe(); } else { modus = "ruhe"; planeLauf(PAUSE_MS); }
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

    function sichtbarkeit(ist) {
      var vorher = sichtbar;
      sichtbar = ist && !document.hidden;
      el.classList.toggle("sichtbar", sichtbar);
      if (sichtbar) {
        if (!geladen && !auftrag) zeige(wahl); // Bilder erst holen, wenn die Büste in den Blick kommt
        if (!gezeichnet) zeichne();
      }
      if (sichtbar === vorher) return;
      cancelAnimationFrame(raf);
      clearTimeout(timer);
      if (!sichtbar || gehalten) return;
      if (ruhig) { ueberblenden(); return; }
      if (modus === "scroll") return; // nachScrollen() übernimmt
      if (phase > 0) { modus = "auto"; laufe(); } else { planeLauf(1400); }
    }

    if (ruhig) el.classList.add("ruhig");
    wahl = waehle();
    agentSchluessel = wahl.ansicht;
    male();
    lage();
    // Ausgangslage der Seite merken, damit schon das erste Scrollen zählt
    var seite = document.scrollingElement || document.documentElement;
    lagen.set(seite, seite.scrollTop);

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
    var nachGroesse = 0;
    window.addEventListener("resize", function () {
      clearTimeout(nachGroesse);
      nachGroesse = setTimeout(lage, 150);
    });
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
        cancelAnimationFrame(raf);
        clearTimeout(timer);
        clearTimeout(scrollTimer);
        el.classList.add("gehalten");
        el.classList.remove("zeigt-agent");
        phase = Math.max(0, Math.min(1, p));
        function fertig() {
          zeichne();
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
      weiter: function () {
        gehalten = false;
        el.classList.remove("gehalten");
        lage();
        var war = sichtbar;
        sichtbar = false;
        sichtbarkeit(war || imBild);
      },
      stand: function () {
        return {
          phase: phase, person: wahl.person.id, ansicht: wahl.ansicht, modus: modus, sichtbar: sichtbar,
          ruhig: ruhig, bereit: bereit, gast: gast, linie: el.style.getPropertyValue("--scan")
        };
      }
    };
  }

  function alle() {
    Array.prototype.forEach.call(document.querySelectorAll("[data-scan-bueste]"), starte);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", alle);
  else alle();
})();

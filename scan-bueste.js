// Scan-Büste: eine freigestellte Figur (Foto) wird von einer leuchtenden Scankante in den
// Weihnachts-KI-Agenten verwandelt und wieder zurück. Leichte eigene Fassung (kein WebGL):
// zwei freigestellte Bilder übereinander, Freilegen per clip-path, Eiskristall-Gitter als
// einmal gezeichnetes Canvas, das eine CSS-Maske an der Scankante sichtbar macht. Kante und
// Kristalle sind auf den Umriss der Figur maskiert.
//
// Was die Figur tut:
// - Scan: Ein voller Durchlauf = Foto -> Agent -> Foto. Die Büste ist am Fenster fixiert;
//   jedes Scrollen der Seite (hinauf oder hinunter) schiebt die Scankante um den Scrollweg
//   weiter, im Leerlauf läuft alle ~5 s ein Durchlauf von selbst. Danach kommt zufällig die
//   nächste Person (nie dieselbe zweimal hintereinander).
// - Mausspur: Wo der Zeiger über der Figur ist, legt eine weiche, nachziehende Spur den
//   Agenten frei und verblasst nach etwa einer Sekunde. Finger: Wischen über der Büste.
// - Blick zur Maus: Die Ansicht (links, frontal, rechts) folgt dem Zeiger im Fenster
//   (linkes, mittleres, rechtes Drittel), jeder Wechsel als kurzes Scan-Band.
// - Sie fängt nie Klicks ab und verdeckt nichts aus `meiden` (weicht nach rechts aus).
// Personen, Ansichten, Agentenbilder, Visiermasken und `meiden`: bueste-konfig.js
// (window.SCAN_BUESTE), muss vor diesem Skript geladen sein.
// Mit prefers-reduced-motion: kein Scan, keine Spur, kein Blickwechsel; Foto und Agent blenden über.
(function () {
  "use strict";

  var DURCHLAUF_MS = 4400;   // voller Durchlauf im Leerlauf
  var PAUSE_MS = 5000;       // Ruhe zwischen zwei Durchläufen
  var SCROLL_WEG = 1300;     // so viele Pixel Scrollen ergeben einen vollen Durchlauf
  var SCROLL_RUHE_MS = 1100; // danach läuft ein angefangener Durchlauf von selbst zu Ende (oder die Büste gleitet hinaus)
  var HIN = 0.44, ZURUECK = 0.56; // Phasen: 0..HIN Foto->Agent, bis ZURUECK Agent, danach Agent->Foto
  var UEBERBLENDEN_MS = 6000; // nur bei reduzierter Bewegung
  var SPUR_MS = 1000;        // so lange klingt die Mausspur ab
  var SPUR_RADIUS = 0.15;    // Radius der Spur als Anteil der Figurbreite
  var BAND_MS = 420;         // Dauer des Scan-Bands beim Blickwechsel
  var FREI_LINKS = 0.08;     // linker Anteil des Felds ist durch die Randblende praktisch leer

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
  // `platz` = Lage des Agentenbilds im Feld (x, y, b, h in CSS-Pixeln); dort liegt auch die Maske.
  function zeichneVisier(canvas, visier, platz) {
    if (!zeichneGitter(canvas, 10, 42, 0.8)) return false;
    var b = canvas.clientWidth, h = canvas.clientHeight;
    var ctx = canvas.getContext("2d");
    ctx.shadowBlur = 0;
    ctx.globalCompositeOperation = "destination-in";
    if (visier && visier.width) {
      if (platz) ctx.drawImage(visier, platz.x, platz.y, platz.b, platz.h);
      else ctx.drawImage(visier, 0, 0, b, h);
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

  var TEXT_TAGS = /^(P|H1|H2|H3|H4|LI|A|SPAN|LABEL|STRONG|EM|SMALL)$/;

  function starte(el) {
    var K = window.SCAN_BUESTE;
    if (!K || !K.personen || !K.personen.length) return;
    var figur = el.querySelector(".bueste-figur");
    // Zwei gleiche Ebenen (Foto + Agent): eine zeigt, die andere nimmt die nächste Wahl auf.
    var ebenen = Array.prototype.map.call(el.querySelectorAll(".bueste-ebene"), function (e) {
      return {
        el: e, foto: e.querySelector(".bueste-foto"), agent: e.querySelector(".bueste-agentbild"),
        visier: e.querySelector(".bueste-visier"), wahl: null, maske: null, bilder: null, konf: null
      };
    });
    var spur = el.querySelector(".bueste-spur");
    var licht = el.querySelector(".bueste-licht");
    var gitter = el.querySelector(".bueste-gitter");
    var ruhig = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var wahl = null, aktiv = 0, bereit = false, geladen = false, auftrag = 0, gast = false;
    var phase = 0, modus = "ruhe", sichtbar = false, gehalten = false;
    var raf = 0, timer = 0, scrollTimer = 0, zuletzt = 0, gezeichnet = false;
    var schnitt = { fOben: 0, fUnten: 0 };
    var lagen = new WeakMap(); // letzte Scrolllage je scrollendem Element
    var lager = {};            // geladene Bilder nach Adresse

    function ansichtenVon(p) { return Object.keys(p.ansichten); }
    function zufaellig(liste) { return liste[Math.floor(Math.random() * liste.length)]; }

    // Zufällige nächste Person und Ansicht; nie dieselbe Person zweimal hintereinander.
    // Mit Maus schaut die neue Person gleich dorthin, wohin der Zeiger zeigt.
    function waehle() {
      var personen = K.personen;
      if (wahl && personen.length > 1) personen = personen.filter(function (p) { return p.id !== wahl.person.id; });
      var person = zufaellig(personen);
      var ansichten = ansichtenVon(person);
      if (hatMaus && blickZiel && person.ansichten[blickZiel]) return { person: person, ansicht: blickZiel };
      if (wahl && K.personen.length === 1 && ansichten.length > 1) {
        ansichten = ansichten.filter(function (a) { return a !== wahl.ansicht; });
      }
      return { person: person, ansicht: zufaellig(ansichten) };
    }

    function laden(src) {
      if (!lager[src]) {
        lager[src] = new Promise(function (fertig) {
          var bild = new Image();
          bild.onload = function () { fertig(bild); };
          bild.onerror = function () { fertig(null); };
          bild.src = src;
        });
      }
      return lager[src];
    }

    function agentVon(ansicht) { return K.agenten[ansicht] || K.agenten.frontal || K.agenten[Object.keys(K.agenten)[0]]; }

    // Lage des Agentenbilds im Feld. Ohne `lage` füllt es das Feld (deckungsgleich zugeschnitten);
    // mit lage { x, y, b } (Prozent der Feldbreite/-höhe/-breite) wird es eingepasst.
    function platzVon(konf, bild) {
      var b = figur.clientWidth, h = figur.clientHeight;
      if (!konf.lage || !bild) return { x: 0, y: 0, b: b, h: h };
      var breite = b * konf.lage.b / 100;
      return { x: b * konf.lage.x / 100, y: h * konf.lage.y / 100, b: breite, h: breite * bild.naturalHeight / bild.naturalWidth };
    }

    function setzeLage(e) {
      if (!e.konf || !e.bilder) return;
      var st = e.agent.style;
      if (e.konf.lage && e.bilder.agent) {
        st.setProperty("left", e.konf.lage.x + "%");
        st.setProperty("top", e.konf.lage.y + "%");
        st.setProperty("width", e.konf.lage.b + "%");
        st.setProperty("height", "auto");
      } else {
        ["left", "top", "width", "height"].forEach(function (n) { st.removeProperty(n); });
      }
    }

    // Kante und Eiskristalle nur über der Figur: Maske = Umriss von Foto und Agent zusammen
    function lichtMaske() {
      var bilder = [], groessen = [], orte = [];
      ebenen.forEach(function (e) {
        if (!e.wahl || !e.el.classList.contains("aktiv")) return;
        bilder.push('url("' + K.ordner + e.wahl.person.ansichten[e.wahl.ansicht] + '")'); groessen.push("100% 100%"); orte.push("0 0");
        bilder.push('url("' + K.ordner + e.konf.bild + '")');
        if (e.konf.lage) {
          var p = platzVon(e.konf, e.bilder.agent);
          groessen.push(p.b.toFixed(1) + "px " + p.h.toFixed(1) + "px"); orte.push(p.x.toFixed(1) + "px " + p.y.toFixed(1) + "px");
        } else { groessen.push("100% 100%"); orte.push("0 0"); }
      });
      ["-webkit-mask-", "mask-"].forEach(function (v) {
        licht.style.setProperty(v + "image", bilder.join(", "));
        licht.style.setProperty(v + "size", groessen.join(", "));
        licht.style.setProperty(v + "position", orte.join(", "));
      });
    }

    // Wahl zeigen: Bilder laden, in die freie Ebene setzen, dann wechseln.
    // art "blende" = weich überblenden (Personenwechsel), "band" = kurzes Scan-Band von oben
    // nach unten (Blickwechsel derselben Person).
    function zeige(neu, art) {
      var nr = ++auftrag;
      var konf = agentVon(neu.ansicht);
      var foto = K.ordner + neu.person.ansichten[neu.ansicht];
      var agentSrc = K.ordner + konf.bild;
      var maske = typeof konf.visier === "string" ? laden(K.ordner + konf.visier) : Promise.resolve(konf.visier);
      bereit = false;
      return Promise.all([laden(foto), laden(agentSrc), maske]).then(function (teile) {
        if (nr !== auftrag) return;
        bandEnde();
        spurEnde();
        var alt = ebenen[aktiv], e = ebenen[1 - aktiv];
        if (!alt.wahl) e = alt; // allererstes Bild: gleich in die aktive Ebene
        e.foto.src = foto;
        if (e.agent.getAttribute("src") !== agentSrc) e.agent.src = agentSrc;
        e.wahl = neu; e.konf = konf; e.maske = teile[2]; e.bilder = { foto: teile[0], agent: teile[1] };
        setzeLage(e);
        if (gezeichnet) zeichneVisier(e.visier, e.maske, konf.lage ? platzVon(konf, e.bilder.agent) : null);
        wahl = neu;
        el.setAttribute("data-person", neu.person.id);
        el.setAttribute("data-ansicht", neu.ansicht);
        bereit = true;
        geladen = true;
        if (e === alt) { e.el.classList.add("aktiv"); lichtMaske(); return; }
        aktiv = 1 - aktiv;
        if (art === "band" && !ruhig && figur.clientWidth) { band(alt, e); return; }
        e.el.classList.add("aktiv");
        alt.el.classList.remove("aktiv");
        lichtMaske();
      });
    }

    // ---- Blickwechsel als kurzes Scan-Band ----
    var bandRaf = 0, bandAlt = null, bandNeu = null, bandStart = 0;
    function band(alt, neu) {
      bandAlt = alt; bandNeu = neu; bandStart = 0;
      el.classList.add("band");
      neu.el.style.setProperty("--e-unten", "100%");
      neu.el.classList.add("aktiv");
      lichtMaske();
      bandRaf = requestAnimationFrame(bandSchritt);
    }
    function bandSchritt(jetzt) {
      if (!bandStart) bandStart = jetzt;
      var w = weich(Math.min(1, (jetzt - bandStart) / BAND_MS));
      bandNeu.el.style.setProperty("--e-unten", ((1 - w) * 100).toFixed(2) + "%");
      bandAlt.el.style.setProperty("--e-oben", (w * 100).toFixed(2) + "%");
      el.style.setProperty("--band-y", (w * 100).toFixed(2) + "%");
      el.style.setProperty("--band", Math.min(1, w * 8, (1 - w) * 8).toFixed(3));
      if (w >= 1) { bandEnde(); blickPruefen(); return; }
      bandRaf = requestAnimationFrame(bandSchritt);
    }
    function bandEnde() {
      if (!bandNeu) return;
      cancelAnimationFrame(bandRaf);
      bandAlt.el.classList.remove("aktiv");
      bandAlt.el.style.removeProperty("--e-oben");
      bandNeu.el.style.removeProperty("--e-unten");
      el.style.setProperty("--band", "0");
      // Klasse erst im nächsten Bild lösen, damit die alte Ebene nicht noch einmal ausblendet
      requestAnimationFrame(function () { if (!bandNeu) el.classList.remove("band"); });
      bandAlt = bandNeu = null;
      lichtMaske();
    }

    // ---- Blick zur Maus: Fensterdrittel bestimmen die Ansicht, mit Hysterese ----
    var hatMaus = false, blickZiel = "";
    function blickAus(x) {
      var t = x / Math.max(1, window.innerWidth), z = blickZiel || "frontal";
      if (z === "links") z = t > 0.38 ? (t > 0.70 ? "rechts" : "frontal") : "links";
      else if (z === "rechts") z = t < 0.62 ? (t < 0.30 ? "links" : "frontal") : "rechts";
      else z = t < 0.30 ? "links" : (t > 0.70 ? "rechts" : "frontal");
      blickZiel = z;
    }
    function blickPruefen() {
      if (!hatMaus || ruhig || gehalten || bandNeu || !bereit || !sichtbar || !wahl) return;
      if (!blickZiel || blickZiel === wahl.ansicht || !wahl.person.ansichten[blickZiel]) return;
      zeige({ person: wahl.person, ansicht: blickZiel }, "band");
    }
    function vorladen() { // alle Ansichten der aktuellen Person, damit der Blickwechsel sofort kommt
      if (!wahl) return;
      ansichtenVon(wahl.person).forEach(function (a) {
        var k = agentVon(a);
        laden(K.ordner + wahl.person.ansichten[a]); laden(K.ordner + k.bild);
        if (typeof k.visier === "string") laden(K.ordner + k.visier);
      });
    }

    // ---- Mausspur: legt den Agenten frei, zieht nach und verblasst ----
    // Ein Canvas über dem Foto: Foto ohne die Spur, darüber der Agent nur in der Spur, die
    // Eiskristalle glitzern mit. Das Foto-Bild selbst ist währenddessen ausgeblendet.
    var punkte = [], spurRaf = 0, letzter = null, hilf = null, hilf2 = null;
    function zeiger(x, y) {
      if (ruhig || gehalten || !bereit || !sichtbar || bandNeu || !spur) return;
      var r = figur.getBoundingClientRect();
      if (!r.width) return;
      var rad = r.width * SPUR_RADIUS;
      if (x < r.left - rad || x > r.right + rad || y < r.top - rad || y > r.bottom + rad) { letzter = null; return; }
      var jetzt = performance.now(), px = (x - r.left) / r.width, py = (y - r.top) / r.height;
      if (letzter && jetzt - letzter.t < 140) {
        var n = Math.min(10, Math.ceil(Math.hypot(px - letzter.x, py - letzter.y) / 0.035));
        for (var i = 1; i < n; i++) punkte.push({ x: letzter.x + (px - letzter.x) * i / n, y: letzter.y + (py - letzter.y) * i / n, t: letzter.t + (jetzt - letzter.t) * i / n });
      }
      letzter = { x: px, y: py, t: jetzt };
      punkte.push(letzter);
      if (punkte.length > 120) punkte.splice(0, punkte.length - 120);
      if (!spurRaf) {
        spurBild(jetzt);
        if (punkte.length) el.classList.add("spur");
      }
    }
    function spurBild(jetzt) {
      spurRaf = 0;
      punkte = punkte.filter(function (p) { return jetzt - p.t < SPUR_MS; });
      var e = ebenen[aktiv];
      if (!punkte.length || !e.bilder || !e.bilder.foto) { spurEnde(); return; }
      var b = figur.clientWidth, h = figur.clientHeight, dpr = Math.min(window.devicePixelRatio || 1, 2);
      var pb = Math.round(b * dpr), ph = Math.round(h * dpr);
      if (!hilf) { hilf = document.createElement("canvas"); hilf2 = document.createElement("canvas"); }
      [spur, hilf, hilf2].forEach(function (c) { if (c.width !== pb || c.height !== ph) { c.width = pb; c.height = ph; } });
      // 1. Spur: weiche Flecken, jüngere kräftiger, ältere größer und blasser (läuft aus wie Flüssigkeit)
      var m = hilf.getContext("2d");
      m.setTransform(dpr, 0, 0, dpr, 0, 0);
      m.clearRect(0, 0, b, h);
      var rad = b * SPUR_RADIUS;
      punkte.forEach(function (p) {
        var alter = (jetzt - p.t) / SPUR_MS, kraft = weich(1 - alter), r = rad * (1 + 0.45 * alter);
        var g = m.createRadialGradient(p.x * b, p.y * h, 0, p.x * b, p.y * h, r);
        g.addColorStop(0, "rgba(255,255,255," + (0.85 * kraft).toFixed(3) + ")");
        g.addColorStop(0.55, "rgba(255,255,255," + (0.5 * kraft).toFixed(3) + ")");
        g.addColorStop(1, "rgba(255,255,255,0)");
        m.fillStyle = g;
        m.fillRect(p.x * b - r, p.y * h - r, 2 * r, 2 * r);
      });
      // 2. Agent nur in der Spur, Eiskristalle darin funkeln
      var a = hilf2.getContext("2d");
      a.setTransform(dpr, 0, 0, dpr, 0, 0);
      a.globalCompositeOperation = "source-over"; a.globalAlpha = 1;
      a.clearRect(0, 0, b, h);
      a.drawImage(hilf, 0, 0, b, h);
      a.globalCompositeOperation = "source-in";
      var p = platzVon(e.konf, e.bilder.agent);
      if (e.bilder.agent) a.drawImage(e.bilder.agent, p.x, p.y, p.b, p.h);
      a.globalCompositeOperation = "source-atop";
      a.globalAlpha = 0.75 + 0.25 * Math.sin(jetzt / 140);
      a.drawImage(e.visier, 0, 0, b, h);
      a.globalAlpha = 0.28 + 0.2 * Math.sin(jetzt / 90);
      a.drawImage(gitter, 0, 0, b, h);
      // 3. Sichtbares Canvas: Foto (im Ausschnitt des Scans) ohne die Spur, darüber der Agent der Spur
      var c = spur.getContext("2d");
      c.setTransform(dpr, 0, 0, dpr, 0, 0);
      c.globalCompositeOperation = "source-over";
      c.clearRect(0, 0, b, h);
      c.save();
      c.beginPath();
      c.rect(0, schnitt.fOben * h, b, Math.max(0, 1 - schnitt.fOben - schnitt.fUnten) * h);
      c.clip();
      c.drawImage(e.bilder.foto, 0, 0, b, h);
      c.restore();
      c.globalCompositeOperation = "destination-out";
      c.drawImage(hilf, 0, 0, b, h);
      c.globalCompositeOperation = "source-over";
      c.drawImage(hilf2, 0, 0, b, h);
      spurRaf = requestAnimationFrame(spurBild);
    }
    function spurEnde() {
      cancelAnimationFrame(spurRaf);
      spurRaf = 0;
      punkte = [];
      letzter = null;
      el.classList.remove("spur");
      if (spur && spur.width) spur.getContext("2d").clearRect(0, 0, spur.width, spur.height);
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
      schnitt.fOben = fOben; schnitt.fUnten = fUnten;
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
      ebenen.forEach(function (e) {
        ok = zeichneVisier(e.visier, e.maske, e.konf && e.konf.lage ? platzVon(e.konf, e.bilder && e.bilder.agent) : null) && ok;
      });
      gezeichnet = ok;
      if (ok) lichtMaske();
    }

    // Zwei Arten zu stehen, per CSS-Variable --bueste-modus:
    // "rand" = steht dauerhaft unten rechts und weicht nur so weit nach rechts aus, dass sie
    //          nichts aus K.meiden verdeckt (ausweichen());
    // "gast" = schmale Fenster ohne Platz: schaut nur beim Scrollen halb herein und steht am
    //          Seitenende ganz da.
    function amEnde() {
      var s = document.scrollingElement || document.documentElement;
      return s.scrollTop + window.innerHeight >= s.scrollHeight - 90;
    }
    function lage() {
      gast = window.getComputedStyle(el).getPropertyValue("--bueste-modus").trim() === "gast";
      if (!gast) { el.classList.remove("herein"); el.classList.remove("ganz"); schutzMessen(); return; }
      el.style.removeProperty("--bueste-weg");
      el.classList.toggle("ganz", amEnde());
    }

    // Was nicht verdeckt werden darf (Türchen, Text, Knöpfe, Chat): Lage im Dokument merken ...
    var schutz = [], schutzTimer = 0;
    function schutzMessen() {
      schutz = [];
      if (gast || !K.meiden) return;
      var sy = window.scrollY, sx = window.scrollX;
      Array.prototype.forEach.call(document.querySelectorAll(K.meiden), function (e) {
        if (el.contains(e)) return;
        var rechtecke;
        if (TEXT_TAGS.test(e.tagName)) { // bei Text zählt die gesetzte Zeile, nicht der Block
          var bereich = document.createRange();
          bereich.selectNodeContents(e);
          rechtecke = bereich.getClientRects();
        } else {
          rechtecke = [e.getBoundingClientRect()];
        }
        Array.prototype.forEach.call(rechtecke, function (r) {
          if (r.width > 1 && r.height > 1) schutz.push({ r: r.right + sx, o: r.top + sy, u: r.bottom + sy });
        });
      });
      ausweichen();
    }
    // ... und beim Scrollen nur so weit nach rechts rücken, dass im Band der Büste nichts davon liegt
    function ausweichen() {
      if (gast) return;
      var b = figur.offsetWidth, h = el.offsetHeight;
      if (!b) return;
      var st = window.getComputedStyle(el);
      var links = document.documentElement.clientWidth - (parseFloat(st.right) || 0) - b + b * FREI_LINKS;
      var unten = window.scrollY + window.innerHeight - (parseFloat(st.bottom) || 0), oben = unten - h;
      var rechts = 0;
      for (var i = 0; i < schutz.length; i++) {
        var s = schutz[i];
        if (s.u > oben + 3 && s.o < unten && s.r > rechts) rechts = s.r;
      }
      var weg = Math.max(0, Math.min(b * 1.05, rechts + 8 - links));
      el.style.setProperty("--bueste-weg", Math.round(weg) + "px");
    }

    function abschluss() {
      phase = 0;
      modus = "ruhe";
      male();
      zeige(waehle(), "blende").then(function () { if (hatMaus) vorladen(); });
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
      if (!weg || !el.offsetWidth) return; // offsetWidth 0 = ausgeblendet (Dialog offen)
      if (gast) el.classList.toggle("ganz", amEnde()); else ausweichen();
      if (gehalten || ruhig) return;
      if (gast) el.classList.add("herein");
      if (!geladen && !auftrag) zeige(wahl, "blende");
      clearTimeout(scrollTimer);
      scrollTimer = setTimeout(nachScrollen, SCROLL_RUHE_MS);
      if (!bereit) return;
      clearTimeout(timer);
      cancelAnimationFrame(raf);
      modus = "scroll";
      phase += weg / SCROLL_WEG;
      if (phase >= 1) { phase = 0; zeige(waehle(), "blende"); }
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
        if (!zeigtAgent) setTimeout(function () { if (!gehalten) zeige(waehle(), "blende"); }, 2600);
        ueberblenden();
      }, UEBERBLENDEN_MS);
    }

    function sichtbarkeit(ist) {
      var vorher = sichtbar;
      sichtbar = ist && !document.hidden;
      el.classList.toggle("sichtbar", sichtbar);
      if (sichtbar) {
        if (!geladen && !auftrag) zeige(wahl, "blende"); // Bilder erst holen, wenn die Büste in den Blick kommt
        if (!gezeichnet) zeichne();
      }
      if (sichtbar === vorher) return;
      cancelAnimationFrame(raf);
      clearTimeout(timer);
      if (!sichtbar) { spurEnde(); return; }
      if (gehalten) return;
      if (ruhig) { ueberblenden(); return; }
      if (modus === "scroll") return; // nachScrollen() übernimmt
      if (phase > 0) { modus = "auto"; laufe(); } else { planeLauf(1400); }
    }

    if (ruhig) el.classList.add("ruhig");
    wahl = waehle();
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
      }, { threshold: 0.2 }).observe(el);
    } else {
      imBild = true; sichtbarkeit(true);
    }
    document.addEventListener("visibilitychange", function () { sichtbarkeit(imBild); });
    document.addEventListener("scroll", beimScrollen, { passive: true, capture: true });
    function neuMessen() { clearTimeout(schutzTimer); schutzTimer = setTimeout(lage, 150); }
    window.addEventListener("resize", neuMessen);
    window.addEventListener("load", neuMessen);
    if ("ResizeObserver" in window) {
      var groesse = 0;
      new ResizeObserver(function () {
        var b = gitter.clientWidth;
        if (b && b !== groesse) { groesse = b; if (sichtbar || gezeichnet) zeichne(); }
      }).observe(gitter);
      // Seite wächst (Türchen geladen, Chat-Antwort): Schutzflächen neu messen
      new ResizeObserver(neuMessen).observe(document.body);
    }

    // Zeiger: am Fenster lauschen, die Büste selbst fängt nie Klicks ab (pointer-events: none)
    if (!ruhig) {
      window.addEventListener("pointermove", function (e) {
        if (e.pointerType === "touch") return; // Finger kommen über touchmove, auch während des Scrollens
        if (e.pointerType === "mouse") {
          if (!hatMaus) { hatMaus = true; vorladen(); }
          blickAus(e.clientX);
          blickPruefen();
        }
        zeiger(e.clientX, e.clientY);
      }, { passive: true });
      // Finger: waagerechtes Wischen über der Büste zeichnet die Spur; passiv, das Scrollen bleibt frei
      window.addEventListener("touchmove", function (e) {
        var t = e.touches && e.touches[0];
        if (t) zeiger(t.clientX, t.clientY);
      }, { passive: true });
    }

    // Für Sichtprüfung und Tests: festen Zustand zeigen bzw. wieder laufen lassen.
    // halte(phase, personId, ansicht) liefert ein Promise, das nach dem Laden der Bilder erfüllt ist.
    el.scanBueste = {
      halte: function (p, personId, ansicht) {
        gehalten = true;
        cancelAnimationFrame(raf);
        clearTimeout(timer);
        clearTimeout(scrollTimer);
        spurEnde();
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
        return zeige(neu, "sofort").then(fertig);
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
          ruhig: ruhig, bereit: bereit, gast: gast, linie: el.style.getPropertyValue("--scan"),
          maus: hatMaus, blick: blickZiel, spur: punkte.length, band: !!bandNeu,
          weg: el.style.getPropertyValue("--bueste-weg")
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

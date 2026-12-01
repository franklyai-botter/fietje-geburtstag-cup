// Hero-Header des Adventskalenders: der echte Bildpaar-Hero der NeuralNautic-Seite (kern/hero, three.js,
// WebGL), hier mit Fietje und dem NN-Helm mit Weihnachtsmütze. Der Kern bringt alles mit: Mausspur legt
// den Helm frei, Leerlauf-Scan-Band, die Figur schaut der Maus nach (links / rechts; die Ansicht führt dieses Modul, siehe blick; Wechsel
// als Scan-Band), Scrollen wandelt das Porträt zum Helm (gepinnte Strecke), Standbild ohne WebGL oder
// bei reduzierter Bewegung.
//
// Dieses Modul ist nur die Einfassung:
// - Der Header steht über dem Kalender und nur, solange der Adventskalender die offene Seite ist.
//   Beim Wechsel auf eine andere Seite wird die Bühne freigegeben (WebGL-Kontext weg), beim Zurückkommen
//   neu aufgebaut.
// - Bilder, Anker und Bühne: images/hero/figuren.json (werkzeug/hero-fotos.py).
// - Knopf „Zum Kalender“ springt hinter die gepinnte Strecke.
import { createHero } from "./kern/hero/hero.js";

// absolute Adresse: hero.css liegt in kern/hero/, eine relative url() in den Stilen (Freistellmaske des Standbilds) würde dort gesucht
const BILDER = new URL("images/hero/", document.baseURI).href;
const wurzel = document.querySelector("[data-hero-kopf]");
const seite = document.getElementById("slide-advent");
let figuren = null, hero = null, lauf = 0;

async function ladeFiguren() {
  if (figuren) return figuren;
  // no-cache: immer beim Server nachfragen, sonst gelten nach einem Bildtausch noch alte Anker und Ausrichtungen
  const antwort = await fetch(BILDER + "figuren.json", { cache: "no-cache" });
  if (!antwort.ok) throw new Error("figuren.json fehlt");
  figuren = await antwort.json();
  return figuren;
}

function markup() {
  const sec = document.createElement("section");
  sec.className = "kopf-buehne";
  sec.setAttribute("aria-label", "Fietje, im Wechsel Foto und Helm mit Weihnachtsmütze");
  sec.innerHTML = `
    <div class="hero__pin">
      <div class="hero__buehne"></div>
      <div class="kopf-text">
        <p class="kopf-zeile">24 Türchen · Dezember 2026</p>
        <h1 class="kopf-titel">Fietjes Adventskalender</h1>
        <button type="button" class="kopf-weiter" data-kopf-weiter>Zum Kalender <span aria-hidden="true">↓</span></button>
      </div>
      <p class="hero__ki">KI-generiert</p>
    </div>`;
  return sec;
}

async function an() {
  if (hero || lauf) return;
  const nr = ++lauf;
  try {
    const cfg = await ladeFiguren();
    if (nr !== lauf || !offen()) return;
    const sec = markup();
    wurzel.replaceChildren(sec);
    sec.querySelector("[data-kopf-weiter]").addEventListener("click", zumKalender);
    // Es gibt zwei Fotos (links, rechts). „frontal“ zeigt in figuren.json nur auf das Bildpaar von links; hier fällt es
    // weg, sonst stünde links dreimal so oft da wie rechts. Welche Ansicht gilt, führt blick (unten) von außen.
    const figuren = structuredClone(cfg);
    for (const f of figuren.saetze[figuren.satz].figuren) if (f.ansichten.links && f.ansichten.rechts) delete f.ansichten.frontal;
    hero = createHero(sec, {
      figuren, pfad: BILDER, leerlaufAb: 6,
      onZustand: (z) => { wurzel.dataset.zustand = z; },
      onAnsicht: (_id, ansicht) => { wurzel.dataset.ansicht = ansicht; },
      onFortschritt: (p) => { wurzel.dataset.fortschritt = p.toFixed(3); },
      onBereit: (modus) => { wurzel.dataset.modus = modus; },
    });
    wurzel.dataset.zustand = "mensch"; wurzel.dataset.ansicht = "links";
    wurzel.heroKopf = hero;
    blick.start(hero);
  } catch (e) {
    console.warn("[hero-kopf] nicht gestartet:", e?.message || e);
    wurzel.hidden = true; document.body.classList.remove("hat-hero-kopf");
  } finally { if (nr === lauf) lauf = 0; }
}

// ---------- Blick: links und rechts gleich oft ----------
// Maus: linke Fensterhälfte -> links, rechte -> rechts, mit Hysterese um die Mitte (kein Flattern). Ohne Mausbewegung
// (4 s) und auf dem Handy wechselt die Ansicht im Takt zufällig zwischen links und rechts, nie mehr als zweimal
// dieselbe hintereinander. Jeder Wechsel läuft im Kern als Scan-Band.
const TAKT_MS = 4500, MAUS_RUHE_MS = 4000, HYSTERESE = 0.06;
const blick = {
  hero: null, jetzt: "links", folge: [], timer: 0, mausZeit: -1e9, maus: null, wechsel: 0,
  /** nächste Leerlauf-Ansicht: zufällig, aber nie ein drittes Mal dieselbe in Folge */
  ziehe() {
    const n = this.folge.length;
    const gesperrt = n >= 2 && this.folge[n - 1] === this.folge[n - 2] ? this.folge[n - 1] : null;
    const wahl = gesperrt ? (gesperrt === "links" ? "rechts" : "links") : (Math.random() < 0.5 ? "links" : "rechts");
    this.folge.push(wahl);
    if (this.folge.length > 8) this.folge.shift();
    return wahl;
  },
  setze(name) {
    if (name !== this.jetzt) this.wechsel++;
    this.jetzt = name;
    this.hero?.setAnsicht(name);
  },
  ausMaus(x) {
    const t = x / Math.max(1, window.innerWidth);
    if (this.jetzt === "links" ? t > 0.5 + HYSTERESE : t < 0.5 - HYSTERESE) this.setze(this.jetzt === "links" ? "rechts" : "links");
  },
  takt() {
    if (!this.hero || document.hidden) return;
    if (performance.now() - this.mausZeit < MAUS_RUHE_MS) return;   // die Maus führt gerade
    this.setze(this.ziehe());
  },
  start(hero) {
    this.stop();
    this.hero = hero;
    this.folge = [];
    this.setze(this.ziehe());                       // auch der erste Eindruck ist mal links, mal rechts
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    this.timer = setInterval(() => this.takt(), TAKT_MS);
    this.maus = (e) => {
      if (e.pointerType !== "mouse") return;
      this.mausZeit = performance.now();
      this.ausMaus(e.clientX);
    };
    window.addEventListener("pointermove", this.maus, { passive: true });
  },
  stop() {
    clearInterval(this.timer); this.timer = 0;
    if (this.maus) window.removeEventListener("pointermove", this.maus);
    this.maus = null; this.hero = null;
  },
};
if (wurzel) wurzel.blick = blick;   // für Proben und Tests

function aus() {
  lauf = 0;
  blick.stop();
  hero?.dispose?.();
  hero = null; wurzel.heroKopf = null;
  wurzel.replaceChildren();
}

const offen = () => !!seite && seite.classList.contains("active");

function zumKalender() {
  const ziel = document.querySelector("#slide-advent .advent-rahmen") || seite;
  const kopfzeile = document.querySelector(".app-header")?.offsetHeight || 0;
  const y = ziel.getBoundingClientRect().top + window.scrollY - kopfzeile - 12;
  const ruhig = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  window.scrollTo({ top: y, behavior: ruhig ? "auto" : "smooth" });
}

function abgleich() {
  const zeigen = offen();
  if (zeigen === !wurzel.hidden && (hero || lauf || !zeigen)) return;
  wurzel.hidden = !zeigen;
  document.body.classList.toggle("hat-hero-kopf", zeigen);
  if (zeigen) { window.scrollTo(0, 0); an(); } else aus();
}

if (wurzel && seite) {
  new MutationObserver(abgleich).observe(seite, { attributes: true, attributeFilter: ["class"] });
  abgleich();
}

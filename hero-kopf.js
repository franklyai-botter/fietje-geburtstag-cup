// Hero-Header des Adventskalenders: der echte Bildpaar-Hero der NeuralNautic-Seite (kern/hero, three.js,
// WebGL), hier mit Fietje und dem NN-Helm mit Weihnachtsmütze. Der Kern bringt alles mit: Mausspur legt
// den Helm frei, Leerlauf-Scan-Band, die Figur schaut der Maus nach (links / frontal / rechts, Wechsel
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
    hero = createHero(sec, {
      figuren: structuredClone(cfg), pfad: BILDER, leerlaufAb: 6,
      onZustand: (z) => { wurzel.dataset.zustand = z; },
      onAnsicht: (_id, ansicht) => { wurzel.dataset.ansicht = ansicht; },
      onFortschritt: (p) => { wurzel.dataset.fortschritt = p.toFixed(3); },
      onBereit: (modus) => { wurzel.dataset.modus = modus; },
    });
    wurzel.dataset.zustand = "mensch"; wurzel.dataset.ansicht = "frontal";
    wurzel.heroKopf = hero;
  } catch (e) {
    console.warn("[hero-kopf] nicht gestartet:", e?.message || e);
    wurzel.hidden = true; document.body.classList.remove("hat-hero-kopf");
  } finally { if (nr === lauf) lauf = 0; }
}

function aus() {
  lauf = 0;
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

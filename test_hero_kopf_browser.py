# Browser-Test Hero-Header (hero-kopf.js, kern/hero): python -m http.server 8000 starten, dann python test_hero_kopf_browser.py
# Verhaltensprobe am echten Header: Mausspur, Blick links/rechts (gleich oft), Leerlauf-Scan, Umwandlung beim Scrollen,
# Kalender darunter erreichbar und klickbar, 390 px, ohne WebGL und mit reduzierter Bewegung das Standbild.
# Bilder gehen nach argv[1] (sonst Temp). Braucht playwright und Pillow. Exit 1 bei Fehlern.
import io, os, sys, tempfile
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

BASE = os.environ.get("FIETJE_TEST_URL", "http://127.0.0.1:8000/")
OUT = sys.argv[1] if len(sys.argv) > 1 else tempfile.gettempdir()
errors, fails = [], []
K = "document.querySelector('[data-hero-kopf]')"
def check(c, m): print("OK  " if c else "FAIL", m); c or fails.append(m)

def horche(pg):
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" and "firebase" not in m.text.lower() else None)
    pg.on("response", lambda r: errors.append(f"404 {r.url}") if r.status == 404 else None)

def starte(pg):
    pg.goto(BASE + "?advent=2026-12-10", wait_until="networkidle")
    pg.wait_for_function(f"{K}.heroKopf && true")
    modus = pg.evaluate(f"{K}.heroKopf.bereit")
    if modus == "gl":
        pg.evaluate(f"{K}.heroKopf.komplett")
        pg.wait_for_function("document.querySelector('.kopf-buehne').classList.contains('hero--gedeckt')", timeout=20000)
    return modus

def kopf_ausschnitt(pg):
    """Bildschirmfoto der Kopfgegend (Mitte der Bühne), ohne den fallenden Schnee am Rand."""
    w, h = pg.viewport_size["width"], pg.viewport_size["height"]
    b = min(w * 0.5, h * 0.45)
    return Image.open(io.BytesIO(pg.screenshot(clip={"x": w / 2 - b / 2, "y": h * 0.3, "width": b, "height": h * 0.45}))).convert("RGB")

def unterschied(a, b):
    """Anteil der Bildpunkte, die sich deutlich unterscheiden."""
    d = ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v > 40 else 0)
    return d.histogram()[255] / (d.width * d.height)

def halte(pg, was, warte=2500):
    pg.evaluate(f"{K}.heroKopf.test({was})"); pg.wait_for_timeout(warte)

with sync_playwright() as p:
    b = p.chromium.launch()

    # ---------- Desktop 1440: Bühne, Mausspur, Blick, Leerlauf, Scrollen ----------
    pg = b.new_page(viewport={"width": 1440, "height": 900}); horche(pg)
    modus = starte(pg)
    check(modus == "gl", f"desktop: WebGL-Bühne läuft ({modus})")
    geo = pg.evaluate(f"""(() => {{ const pin = {K}.querySelector('.hero__pin').getBoundingClientRect(), c = {K}.querySelector('canvas.hero__canvas');
        return {{ breit: Math.abs(pin.width - document.documentElement.clientWidth) <= 1, hoch: Math.abs(pin.height - innerHeight) <= 1,
                 canvas: !!c && c.width > 0, ki: {K}.querySelector('.hero__ki').textContent.trim(), ueberlauf: document.documentElement.scrollWidth > innerWidth }}; }})()""")
    check(geo["breit"] and geo["hoch"] and geo["canvas"], "desktop: Header in voller Breite und Bildschirmhöhe, Canvas da")
    check(geo["ki"] == "KI-generiert", "desktop: Hinweis KI-generiert am Header")
    check(not geo["ueberlauf"], "desktop: kein horizontaler Überlauf")
    if modus == "gl":
        # Das Netz mit Eiskristallen läuft hinter der freigestellten Figur und würde die Bildvergleiche unten verrauschen:
        # für die Messungen anhalten (es bleibt als Standbild stehen).
        pg.evaluate("window.adventNetze && window.adventNetze.forEach(n => n.stop())")
        # Foto und Helm sind verschiedene Bilder, je Ansicht (Zustände über die Test-Schnittstelle des Kerns festgehalten)
        bilder = {}
        for ansicht in ("links", "rechts"):
            halte(pg, f"{{auto:false, zeitHalt:true, ansicht:'{ansicht}', band:[-9,-9]}}", 3500)
            bilder[ansicht] = kopf_ausschnitt(pg)
            pg.screenshot(path=f"{OUT}/kopf_desktop_foto_{ansicht}.png")
            check(pg.evaluate(f"{K}.dataset.ansicht") == ansicht, f"desktop: Ansicht {ansicht} gezeigt")
        # zwei Ansichten: das echte Foto und sein Spiegelbild; eine Frontansicht gibt es nicht
        check(unterschied(bilder["links"], bilder["rechts"]) > 0.08, "desktop: links und rechts zeigen verschiedene Bilder")
        check(pg.evaluate(f"{K}.dataset.ansicht") in ("links", "rechts"), "desktop: keine Frontansicht im Spiel")
        halte(pg, "{auto:false, zeitHalt:true, ansicht:'links', band:[-9,-9], kraft:1}", 3500)
        exo = kopf_ausschnitt(pg); pg.screenshot(path=f"{OUT}/kopf_desktop_helm_links.png")
        check(unterschied(bilder["links"], exo) > 0.2, f"desktop: Helm ersetzt das Foto ({unterschied(bilder['links'], exo):.2f})")
        halte(pg, "{auto:false, zeitHalt:true, ansicht:'links', band:[-9,-9]}", 3500)
        ruhe = kopf_ausschnitt(pg)

        # Mausspur: echte Zeigerbewegung quer übers Gesicht legt den Helm frei (Ansicht festgehalten, Leerlauf aus,
        # damit nur die Spur das Bild ändert). Die Spur verblasst nach etwa einer Sekunde, deshalb der beste von drei Zügen.
        pg.evaluate(f"{K}.heroKopf.test({{auto:false, ansicht:'links', band:[-9,-9]}})"); pg.wait_for_timeout(600)
        still = unterschied(ruhe, kopf_ausschnitt(pg))   # ohne Zeiger ändert sich nichts: Vergleichswert
        groesste = 0.0
        for zug in range(3):
            pg.mouse.move(510, 520 + 20 * zug)          # zügig quer über das Gesicht: die Spur wächst mit dem Tempo des Zeigers
            for i in range(1, 22):
                pg.mouse.move(510 + 20 * i, 520 + 20 * zug + 2 * i, steps=2); pg.wait_for_timeout(18)
            spur = kopf_ausschnitt(pg)
            groesste = max(groesste, unterschied(ruhe, spur))
            if zug == 0: pg.screenshot(path=f"{OUT}/kopf_desktop_mausspur.png")
            if groesste > 0.01: break
        # Im Test rechnet die Bühne ohne Grafikkarte (wenige Bilder je Sekunde), die Spur ist beim Foto schon am Verblassen:
        # verlangt wird eine deutliche Änderung gegenüber dem ruhenden Bild, nicht eine bestimmte Fläche.
        check(groesste > 0.004 and groesste > 4 * still, f"desktop: Mausspur legt den Helm frei ({groesste:.3f}, in Ruhe {still:.4f})")
        pg.evaluate(f"{K}.heroKopf.test()")

        # Blick folgt der Maus: rechte Fensterhälfte -> rechts, linke -> links, um die Mitte bleibt er (Hysterese)
        for x, soll in ((1380, "rechts"), (60, "links"), (1000, "rechts"), (740, "rechts"), (700, "rechts"), (600, "links"), (740, "links")):
            pg.mouse.move(x, 430, steps=6)
            try:
                pg.wait_for_function(f"{K}.blick.jetzt === '{soll}' && {K}.dataset.ansicht === '{soll}'", timeout=15000); ok = True
            except Exception: ok = False
            check(ok, f"desktop: Maus bei x={x} -> Blick {soll}")
        # Leerlauf-Folge: 200 Züge, links und rechts etwa gleich oft, nie dreimal dieselbe in Folge
        zuege = pg.evaluate(f"(() => {{ const b = {K}.blick, alt = b.folge; b.folge = []; const z = Array.from({{length: 200}}, () => b.ziehe()); b.folge = alt; return z; }})()")
        links = zuege.count("links")
        laengste = max(len(t) for t in "".join("L" if z == "links" else "R" for z in zuege).replace("LR", "L R").replace("RL", "R L").split())
        check(80 <= links <= 120 and set(zuege) == {"links", "rechts"}, f"desktop: Leerlauf-Folge ausgeglichen ({links} links, {200 - links} rechts von 200)")
        check(laengste <= 2, f"desktop: nie mehr als zweimal dieselbe Ansicht in Folge (längste Folge {laengste})")

        # Leerlauf: ohne Eingabe läuft ein Scan-Band über das Porträt (erstes nach 6 s)
        pg.mouse.move(720, 880); pg.wait_for_timeout(1800)
        basis, groesster = kopf_ausschnitt(pg), 0.0
        for _ in range(40):
            pg.wait_for_timeout(350)
            groesster = max(groesster, unterschied(basis, kopf_ausschnitt(pg)))
            if groesster > 0.015: break
        check(groesster > 0.015, f"desktop: Leerlauf-Scan läuft von selbst ({groesster:.3f})")

        # Scrollen: Umwandlung zum Helm, rückwärts wieder Foto
        weg = pg.evaluate("document.querySelector('.kopf-buehne').offsetHeight - innerHeight")
        pg.evaluate(f"window.scrollTo({{top: {weg * 0.33}, behavior: 'instant'}})"); pg.wait_for_timeout(1500)
        pg.screenshot(path=f"{OUT}/kopf_desktop_scroll_mitte.png")
        check(pg.evaluate(f"{K}.dataset.zustand") == "mensch" and 0.3 < float(pg.evaluate(f"{K}.dataset.fortschritt")) < 0.36, "desktop: Scrollen führt den Fortschritt (0,33, noch Foto)")
        pg.evaluate(f"window.scrollTo({{top: {weg * 0.8}, behavior: 'instant'}})")
        pg.wait_for_function(f"{K}.dataset.zustand === 'exo'", timeout=12000)
        gepinnt = pg.evaluate(f"{K}.querySelector('.hero__pin').getBoundingClientRect().top")
        check(gepinnt == 0, "desktop: Bühne bleibt beim Umwandeln gepinnt, Zustand Helm")
        pg.screenshot(path=f"{OUT}/kopf_desktop_scroll_helm.png")
        pg.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
        pg.wait_for_function(f"{K}.dataset.zustand === 'mensch'", timeout=12000)
        check(True, "desktop: zurückgescrollt steht wieder das Foto")

    # Kalender darunter erreichbar und klickbar
    pg.click("[data-kopf-weiter]")
    pg.wait_for_function("(() => { const r = document.querySelector('.advent-rahmen').getBoundingClientRect(); return r.top >= 0 && r.top < innerHeight * 0.35; })()", timeout=8000)
    pg.screenshot(path=f"{OUT}/kopf_desktop_kalender.png")
    pg.click("#advent-door-2"); pg.wait_for_timeout(400)
    check(pg.locator("#advent-modal.open").count() == 1, "desktop: Türchen unter dem Header öffnet per Klick")
    pg.click("#advent-modal-close")
    # Seitenwechsel gibt die Bühne frei, Rückkehr baut sie neu auf
    pg.evaluate("window.app.switchSlide('chat')"); pg.wait_for_timeout(900)
    check(pg.locator("[data-hero-kopf]").is_hidden() and pg.locator("[data-hero-kopf] canvas").count() == 0, "desktop: Chat-Seite ohne Header, Bühne freigegeben")
    pg.evaluate("window.app.switchSlide('advent')")
    pg.wait_for_function(f"{K}.heroKopf && !{K}.hidden", timeout=8000)
    check(pg.evaluate(f"{K}.heroKopf.bereit") == modus and pg.evaluate("scrollY") == 0, "desktop: zurück auf dem Kalender steht der Header wieder oben")
    pg.close()

    # ---------- Handy 390 ----------
    ctx = b.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True, device_scale_factor=2)
    pg = ctx.new_page(); horche(pg)
    modus = starte(pg)
    geo = pg.evaluate(f"""(() => {{ const pin = {K}.querySelector('.hero__pin').getBoundingClientRect(), t = {K}.querySelector('.kopf-titel').getBoundingClientRect(),
        k = {K}.querySelector('[data-kopf-weiter]').getBoundingClientRect();
        return {{ breit: Math.abs(pin.width - innerWidth) <= 1, hoch: Math.abs(pin.height - innerHeight) <= 1, ueberlauf: document.documentElement.scrollWidth > innerWidth,
                 titel: t.left >= 0 && t.right <= innerWidth && t.top >= 80, knopf: k.left >= 0 && k.right <= innerWidth && k.bottom <= innerHeight && k.height >= 44 }}; }})()""")
    check(geo["breit"] and geo["hoch"] and not geo["ueberlauf"], f"handy: Header füllt 390 px ohne Überlauf ({modus})")
    check(geo["titel"] and geo["knopf"], "handy: Titel und Knopf liegen im Fenster, Knopf mindestens 44 px hoch")
    pg.wait_for_timeout(1500); pg.screenshot(path=f"{OUT}/kopf_handy_start.png")
    pg.tap("[data-kopf-weiter]")
    pg.wait_for_function("(() => { const r = document.querySelector('.advent-rahmen').getBoundingClientRect(); return r.top >= 0 && r.top < innerHeight * 0.4; })()", timeout=8000)
    pg.tap("#advent-door-2"); pg.wait_for_timeout(400)
    check(pg.locator("#advent-modal.open").count() == 1, "handy: Türchen unter dem Header öffnet per Tippen")
    pg.screenshot(path=f"{OUT}/kopf_handy_kalender.png")
    ctx.close()

    # ---------- Ohne WebGL: Standbild ----------
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    ctx.add_init_script("const alt = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (art, ...r) { return /webgl/.test(art) ? null : alt.call(this, art, ...r); };")
    pg = ctx.new_page(); horche(pg)
    modus = starte(pg)
    still = pg.evaluate(f"""(() => {{ const i = {K}.querySelector('.hero__bild img'), r = i.getBoundingClientRect();
        return {{ klasse: document.querySelector('.kopf-buehne').classList.contains('hero--still'), geladen: i.complete && i.naturalWidth > 0, sichtbar: r.width > 200 && getComputedStyle(i.parentElement).visibility !== 'hidden',
                 src: i.currentSrc, hoehe: document.querySelector('.kopf-buehne').offsetHeight, rahmen: document.querySelector('.advent-rahmen').getBoundingClientRect().top }}; }})()""")
    check(modus == "still" and still["klasse"], f"ohne WebGL: Standbild statt Bühne ({modus})")
    check(still["geladen"] and still["sichtbar"] and "images/hero/fietje-" in still["src"], "ohne WebGL: Fietjes Foto steht da")
    check(abs(still["hoehe"] - 900) <= 1 and still["rahmen"] >= 899, "ohne WebGL: eine Bildschirmhöhe, Kalender direkt darunter")
    pg.screenshot(path=f"{OUT}/kopf_ohne_webgl.png")
    ctx.close()

    # ---------- Reduzierte Bewegung: Standbild ----------
    ctx = b.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
    pg = ctx.new_page(); horche(pg)
    modus = starte(pg)
    check(modus == "still", f"reduzierte Bewegung: Standbild ({modus})")
    ctx.close()
    b.close()

print("JS-Fehler:", errors or "keine")
sys.exit(1 if fails or errors else 0)

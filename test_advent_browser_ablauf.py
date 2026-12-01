# Browser-Test Adventskalender (Ablauf): python -m http.server 8000 starten, dann python test_advent_browser_ablauf.py
import sys
from playwright.sync_api import sync_playwright
import os, tempfile
BASE = os.environ.get("FIETJE_TEST_URL", "http://127.0.0.1:8000/")
OUT = sys.argv[1] if len(sys.argv) > 1 else tempfile.gettempdir()
errors, fails = [], []
def check(cond, msg):
    (print("OK  ", msg) if cond else (fails.append(msg), print("FAIL", msg)))

FOTO_GELADEN = "(() => { const i = document.querySelector('.advent-modal-photo'); return !!i && i.complete && i.naturalWidth > 0; })()"

with sync_playwright() as p:
    b = p.chromium.launch()
    for vp, w, h in (("phone", 375, 812), ("desktop", 1366, 900)):
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.on("console", lambda m: errors.append(m.text) if m.type == "error" and "firebase" not in m.text.lower() else None)
        fehlende = []
        pg.on("response", lambda r: fehlende.append(r.url) if r.status == 404 else None)

        # Oktober (simuliert, unabhängig vom echten Datum): Kalender versteckt, Startseite unverändert
        pg.goto(BASE + "?advent=2026-10-01", wait_until="networkidle")
        check(pg.locator("#btn-advent").is_hidden(), f"{vp}: Oktober – Advent-Button versteckt")
        check("15. Geburtstag" in pg.inner_text("#slide-home h1"), f"{vp}: Oktober – Geburtstags-Startseite")
        check(pg.locator("#slide-chat .chat-layout").count() == 1, f"{vp}: Chat liegt auf der Chat-Seite")
        check(pg.locator("[data-hero-kopf]").is_hidden(), f"{vp}: Oktober – kein Hero-Header")

        # 1.12.: nur Türchen 1 offen
        pg.goto(BASE + "?advent=2026-12-01", wait_until="networkidle")
        pg.evaluate("window.app.switchSlide('advent')"); pg.wait_for_timeout(500)
        check(pg.locator(".advent-door.locked").count() == 23, f"{vp}: 23 gesperrt am 1.12.")
        check("today" in pg.get_attribute("#advent-door-1", "class"), f"{vp}: Türchen 1 = heute")

        # 10.12.: Türchen 1-10 offen, 11 zu
        pg.goto(BASE + "?advent=2026-12-10", wait_until="networkidle")
        # Ausgaben-Modell (ausgaben.js, 30.11.2026): im Advent ist der Kalender die Startseite,
        # die Geburtstagsseite bleibt unverändert als Erinnerung.
        pg.wait_for_timeout(500)
        check(pg.locator("#slide-advent").is_visible(), f"{vp}: Kalender ist die Startseite")
        check("Geburtstag" in pg.inner_text("#slide-home h1"), f"{vp}: Geburtstagsseite unverändert")
        check(pg.locator(".advent-door").count() == 24, f"{vp}: 24 Türchen")
        check(pg.locator(".advent-door.locked").count() == 14, f"{vp}: 14 gesperrt am 10.12.")
        check("today" in pg.get_attribute("#advent-door-10", "class"), f"{vp}: Türchen 10 = heute")
        overflow = pg.evaluate("document.documentElement.scrollWidth > window.innerWidth")
        check(not overflow, f"{vp}: kein horizontaler Überlauf")
        # Innere Container prüfen: overflow:hidden würde ein herausragendes Raster verbergen
        passt = pg.evaluate("""(() => { const r = document.querySelector('.advent-rahmen').getBoundingClientRect();
            return [...document.querySelectorAll('.advent-door')].every(d => { const q = d.getBoundingClientRect(); return q.left >= r.left && q.right <= r.right && q.width >= 56; }); })()""")
        check(passt, f"{vp}: alle Türchen liegen im Rahmen und sind mindestens 56 px breit")
        spalten = pg.evaluate("getComputedStyle(document.getElementById('advent-grid')).gridTemplateColumns.split(' ').length")
        check(spalten == (4 if vp == "phone" else 6), f"{vp}: {spalten} Spalten")
        check(pg.evaluate("document.fonts.check(\"40px 'Great Vibes'\")"), f"{vp}: Schrift Great Vibes geladen")
        check(pg.evaluate("document.querySelectorAll('#advent-deko-sprite symbol').length") >= 11, f"{vp}: Deko-Sprite eingebettet")
        # Hero-Header (hero-kopf.js, kern/hero): volle Breite über dem Kalender, erste Bildschirmhöhe, Hinweis sichtbar.
        pg.wait_for_function("document.querySelector('[data-hero-kopf]').heroKopf && true")
        modus = pg.evaluate("document.querySelector('[data-hero-kopf]').heroKopf.bereit")
        kopf = pg.evaluate("""(() => { const e = document.querySelector('[data-hero-kopf]'), pin = e.querySelector('.hero__pin').getBoundingClientRect();
            const rahmen = document.querySelector('.advent-rahmen').getBoundingClientRect(), b = e.getBoundingClientRect();
            return { breit: Math.abs(pin.width - document.documentElement.clientWidth) <= 1, hoch: Math.abs(pin.height - innerHeight) <= 1, oben: pin.top === 0,
                     darunter: rahmen.top >= b.bottom - 1, strecke: b.height > innerHeight * 1.5,
                     hinweis: e.querySelector('.hero__ki').textContent.trim(), titel: e.querySelector('.kopf-titel').textContent.trim(),
                     bild: (e.querySelector('.hero__bild img') || {}).currentSrc || '' }; })()""")
        check(modus in ("gl", "still"), f"{vp}: Hero-Header gestartet ({modus})")
        check(kopf["breit"] and kopf["hoch"] and kopf["oben"], f"{vp}: Header füllt die volle Breite und die erste Bildschirmhöhe")
        check(kopf["darunter"] and kopf["strecke"], f"{vp}: Kalender steht unter dem Header (nach der gepinnten Strecke)")
        check(kopf["hinweis"] == "KI-generiert" and kopf["titel"] == "Fietjes Adventskalender", f"{vp}: Header mit Titel und Hinweis KI-generiert")
        check("images/hero/fietje-frontal-" in kopf["bild"], f"{vp}: Header zeigt Fietjes Foto ({kopf['bild'].rsplit('/', 1)[-1]})")
        if modus == "gl":
            # Scrollen wandelt das Porträt zum Helm
            pg.evaluate("(() => { const e = document.querySelector('.kopf-buehne'); window.scrollTo({top: (e.offsetHeight - innerHeight) * 0.8, behavior: 'instant'}); })()")
            pg.wait_for_function("document.querySelector('[data-hero-kopf]').dataset.zustand === 'exo'", timeout=15000)
            nach = pg.evaluate("document.querySelector('[data-hero-kopf]').dataset.fortschritt")
            check(0.7 < float(nach) < 0.9, f"{vp}: Scrollen wandelt zum Helm (Fortschritt {nach}, Zustand exo)")
        # Knopf „Zum Kalender“ springt hinter die Strecke: das Brett steht oben im Fenster
        pg.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
        pg.click("[data-kopf-weiter]")
        pg.wait_for_function("(() => { const r = document.querySelector('.advent-rahmen').getBoundingClientRect(); return r.top >= 0 && r.top < innerHeight * 0.35; })()", timeout=8000)
        check(True, f"{vp}: „Zum Kalender“ führt zum Brett")
        pg.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
        pg.screenshot(path=f"{OUT}/advent_{vp}_grid.png", full_page=True)

        # Chat unter dem Kalender: dieselbe Fläche, kein Duplikat
        check(pg.locator("#advent-chat-slot .chat-layout").count() == 1 and pg.locator(".chat-layout").count() == 1, f"{vp}: Chat liegt unter dem Kalender")
        check(pg.locator("#advent-chat-slot #chat-form").is_visible(), f"{vp}: Chat-Formular sichtbar")
        check("Weihnachtspost" in pg.inner_text(".advent-post-titel"), f"{vp}: Titel Weihnachtspost")

        # Gesperrtes Türchen öffnet nicht, zeigt aber den Hinweis
        pg.click("#advent-door-11", force=True); pg.wait_for_timeout(400)
        check(not pg.locator("#advent-modal.open").count(), f"{vp}: Türchen 11 bleibt zu")
        check(pg.locator("#advent-hinweis.sichtbar").count() == 1 and "geht am 11. Dezember auf" in pg.inner_text("#advent-hinweis"), f"{vp}: Hinweis „geht am 11. Dezember auf“")
        im_bild = pg.evaluate("(() => { const r = document.getElementById('advent-hinweis').getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight && r.left >= 0 && r.right <= innerWidth; })()")
        check(im_bild, f"{vp}: Hinweis liegt im sichtbaren Fenster")

        # Foto-Türchen mit Quiz als Zusatz
        check(pg.locator("#advent-door-2 .advent-door-thumb").count() == 0, f"{vp}: ungeöffnetes Türchen ohne Vorschaubild")
        pg.click("#advent-door-2"); pg.wait_for_timeout(300)
        check(pg.locator("#advent-modal.open").count() == 1, f"{vp}: Türchen 2 öffnet")
        pg.wait_for_function(FOTO_GELADEN)
        check("images/advent/tuer-02.jpg" in pg.get_attribute(".advent-modal-photo", "src"), f"{vp}: Türchen 2 zeigt sein neues Foto")
        check(len(pg.inner_text("#advent-modal-body figcaption").strip()) > 10, f"{vp}: Bildunterschrift vorhanden")
        foto_vor_zusatz = pg.evaluate("document.querySelector('.advent-modal-photo').compareDocumentPosition(document.querySelector('.advent-zusatz')) & Node.DOCUMENT_POSITION_FOLLOWING")
        check(bool(foto_vor_zusatz), f"{vp}: Zusatz steht unter dem Foto")
        pg.click(".advent-quiz-option[data-index='1']")
        check("Richtig" in pg.inner_text("#advent-quiz-result"), f"{vp}: Quiz richtig erkannt")
        pg.screenshot(path=f"{OUT}/advent_{vp}_quiz.png")
        pg.click("#advent-modal-close")
        thumb = pg.evaluate("(() => { const i = document.querySelector('#advent-door-2 .advent-door-thumb'); return i ? [i.loading, i.getAttribute('width'), i.getAttribute('height')] : null; })()")
        check(thumb == ["lazy", "160", "160"], f"{vp}: geöffnetes Türchen zeigt Vorschaubild (lazy, 160x160)")

        # Spiel-Türchen: Foto, darunter der Sprung ins Spiel; der Chat zieht zurück
        pg.click("#advent-door-3"); pg.wait_for_timeout(300)
        pg.wait_for_function(FOTO_GELADEN)
        pg.click(".advent-play-btn"); pg.wait_for_timeout(600)
        check(pg.locator("#slide-cup-penalty").is_visible(), f"{vp}: Spiel-Türchen startet Elfmeter")
        check(pg.locator("#slide-chat > .chat-layout").count() == 1, f"{vp}: Chat liegt wieder auf der Chat-Seite")
        check(pg.locator("[data-hero-kopf]").is_hidden() and pg.locator("[data-hero-kopf] canvas").count() == 0, f"{vp}: Header weg, sobald der Kalender nicht offen ist")

        # Merkt sich geöffnete Türchen
        pg.goto(BASE + "?advent=2026-12-10", wait_until="networkidle")
        check("opened" in pg.get_attribute("#advent-door-2", "class"), f"{vp}: Türchen 2 als geöffnet gemerkt")
        check(pg.locator("#advent-door-2 .advent-door-thumb").count() == 1, f"{vp}: Vorschaubild nach Neuladen")

        # Heiligabend: alle 24 Türchen zeigen ein Foto
        pg.goto(BASE + "?advent=alle", wait_until="networkidle")
        pg.evaluate("window.app.switchSlide('advent')"); pg.wait_for_timeout(500)
        check(pg.locator(".advent-door.locked").count() == 0, f"{vp}: alle offen")
        if vp == "desktop":
            for tag in range(1, 25):
                pg.evaluate(f"window.advent.openAdventDoor({tag})")
                pg.wait_for_function(FOTO_GELADEN)
                pg.evaluate("window.advent.closeAdventModal()")
            check(pg.locator(".advent-door.opened .advent-door-thumb").count() == 24, "desktop: 24 Türchen mit Foto und Vorschaubild")
        pg.click("#advent-door-24"); pg.wait_for_timeout(300)
        check("Papey" in pg.inner_text(".advent-modal-signature"), f"{vp}: Türchen 24 mit Gruß")
        pg.screenshot(path=f"{OUT}/advent_{vp}_24.png")

        # Burger-Menü (nur Handy)
        if vp == "phone":
            pg.click("#advent-modal-close")
            pg.click("#nav-toggle"); pg.wait_for_timeout(200)
            check(pg.locator("#btn-advent").is_visible(), "phone: Burger-Menü zeigt Advent-Eintrag")
            pg.click("#btn-chat"); pg.wait_for_timeout(500)
            check(pg.locator("#slide-chat").is_visible() and not pg.locator("#main-nav.open").count(), "phone: Menü schließt nach Auswahl")
            check(pg.locator("#slide-chat #chat-form").is_visible(), "phone: Chat-Seite zeigt den Chat")
        check(not fehlende, f"{vp}: keine 404-Abrufe {fehlende}")
        pg.close()
    b.close()
print("JS-Fehler:", errors or "keine")
sys.exit(1 if fails or errors else 0)

# Browser-Test Adventskalender (Grenzfälle): python -m http.server 8000 starten, dann python test_advent_browser_grenzfaelle.py
import sys
from playwright.sync_api import sync_playwright
import os, tempfile
BASE = os.environ.get("FIETJE_TEST_URL", "http://127.0.0.1:8000/"); OUT = sys.argv[1] if len(sys.argv) > 1 else tempfile.gettempdir()
errors, fails = [], []
def check(c, m): print("OK  " if c else "FAIL", m); c or fails.append(m)
FOTO_GELADEN = "(() => { const i = document.querySelector('.advent-modal-photo'); return !!i && i.complete && i.naturalWidth > 0; })()"
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 390, "height": 844})
    pg.on("pageerror", lambda e: errors.append(str(e)))
    # Oktober-Parameter: kein Advent
    pg.goto(BASE + "?advent=2026-10-01", wait_until="networkidle")
    check(pg.locator("#btn-advent").is_hidden() and "Geburtstag" in pg.inner_text("#slide-home h1"), "?advent=2026-10-01: kein Advent")
    # ungültiger Parameter wird ignoriert: es gilt das echte Datum, genau wie ohne Parameter
    pg.goto(BASE, wait_until="networkidle")
    echt = pg.evaluate("[window.advent.adventToday(), document.querySelectorAll('.advent-door.locked').length]")
    pg.goto(BASE + "?advent=quatsch", wait_until="networkidle")
    check(pg.evaluate("[window.advent.adventToday(), document.querySelectorAll('.advent-door.locked').length]") == echt, f"?advent=quatsch: wie ohne Parameter {echt}")
    # Archiv nach Saison
    pg.goto(BASE + "?advent=2027-02-01", wait_until="networkidle")
    check(pg.get_attribute("#btn-advent", "hidden") is None, "Feb 2027: Kalender als Archiv erreichbar")
    check("Geburtstag" in pg.inner_text("#slide-home h1"), "Feb 2027: Startseite zurück auf Geburtstag")
    # kaputter localStorage
    for bad in ('null', '{}', '"12"', 'kaputt{'):
        pg.evaluate(f"localStorage.setItem('fietje_advent_2026_opened', {bad!r})")
        pg.goto(BASE + "?advent=2026-12-10", wait_until="networkidle")
        check(pg.locator(".advent-door").count() == 24 and pg.locator(".advent-door.opened").count() == 0, f"localStorage {bad}: Raster ok")
    # gemerktes, aber noch verschlossenes Türchen (Datum zurückgestellt): kein Vorschaubild verrät das Foto
    pg.evaluate("localStorage.setItem('fietje_advent_2026_opened', '[20]')")
    pg.goto(BASE + "?advent=2026-12-10", wait_until="networkidle")
    check(pg.locator("#advent-door-20 .advent-door-thumb").count() == 0, "verschlossenes Türchen zeigt kein Vorschaubild")
    pg.evaluate("localStorage.removeItem('fietje_advent_2026_opened')")

    # Eigenes Foto: eingetragener Dateiname wird aus images/advent/ genommen
    pg.evaluate("window.app.switchSlide('advent')"); pg.wait_for_timeout(500)
    # Seit 30.11.2026 ist der Platzhalter ab Tag 2 die Weihnachtskarte, und Tür 5 hat ein eigenes Foto.
    pg.evaluate("ADVENT_TUERCHEN[5].foto = ''")
    check(pg.evaluate("window.advent.adventFotoPfad(5)") == "images/advent/weihnachtskarte.svg", "ohne Eintrag: Platzhalter")
    pg.evaluate("ADVENT_TUERCHEN[5].foto = 'tuer-05.jpg'")
    check(pg.evaluate("window.advent.adventFotoPfad(5)") == "images/advent/tuer-05.jpg", "mit Eintrag: images/advent/tuer-05.jpg")
    # Eine Datei, die es nicht gibt (Tippfehler): das Sicherheitsnetz zeigt den Platzhalter statt eines kaputten Bildes
    pg.evaluate("ADVENT_TUERCHEN[5].foto = 'gibt-es-nicht.jpg'")
    pg.click("#advent-door-5"); pg.wait_for_function(FOTO_GELADEN)
    check("images/advent/weihnachtskarte.svg" in pg.evaluate("document.querySelector('.advent-modal-photo').src"), "fehlende Datei: Platzhalter im Foto-Fenster")
    check(pg.evaluate("document.activeElement.id") == "advent-modal-close", "Fokus im Modal")
    kein_ueberlauf = pg.evaluate("(() => { const c = document.querySelector('.advent-modal-card').getBoundingClientRect(); return c.left >= 0 && c.right <= innerWidth && c.bottom <= innerHeight; })()")
    check(kein_ueberlauf, "Foto-Fenster passt in den Bildschirm")
    pg.screenshot(path=f"{OUT}/advent_foto.png")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
    check(not pg.locator("#advent-modal.open").count(), "Escape schließt")
    pg.wait_for_function("(() => { const i = document.querySelector('#advent-door-5 .advent-door-thumb'); return !!i && i.complete && i.naturalWidth > 0; })()")
    check("images/advent/weihnachtskarte.svg" in pg.evaluate("document.querySelector('#advent-door-5 .advent-door-thumb').src"), "fehlende Datei: Platzhalter im Vorschaubild")
    pg.close()

    # Weniger Bewegung: kein Schneefall
    ctx = b.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(BASE + "?advent=2026-12-10", wait_until="networkidle")
    pg.evaluate("window.app.switchSlide('advent')"); pg.wait_for_timeout(600)
    check(pg.evaluate("getComputedStyle(document.getElementById('advent-schnee')).display") == "none", "reduced-motion: Schnee-Canvas ausgeblendet")
    check(pg.evaluate("getComputedStyle(document.getElementById('advent-door-10')).animationName") == "none", "reduced-motion: Türchen pulsiert nicht")
    ctx.close()

    # Desktop 900 px: Navigation passt
    pg = b.new_page(viewport={"width": 900, "height": 800})
    pg.goto(BASE + "?advent=2026-12-10", wait_until="networkidle")
    nav = pg.evaluate("(() => { const n=document.getElementById('main-nav').getBoundingClientRect(); const l=document.querySelector('.logo').getBoundingClientRect(); return {right:n.right, left:n.left, logoRight:l.right, W:innerWidth, sw:document.documentElement.scrollWidth}; })()")
    print(nav)
    check(nav["right"] <= nav["W"] and nav["left"] >= nav["logoRight"], "900px: Navigation passt neben Logo")
    pg.evaluate("window.app.switchSlide('advent')"); pg.wait_for_timeout(600)
    check(pg.evaluate("document.documentElement.scrollWidth <= innerWidth"), "900px: Kalender ohne horizontalen Überlauf")
    pg.screenshot(path=f"{OUT}/advent_900.png")
    b.close()
print("JS-Fehler:", errors or "keine"); sys.exit(1 if fails or errors else 0)

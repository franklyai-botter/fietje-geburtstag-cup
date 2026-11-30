# Browser-Test Adventskalender (Grenzfälle): python -m http.server 8000 starten, dann python test_advent_browser_grenzfaelle.py
import sys
from playwright.sync_api import sync_playwright
import os, tempfile
BASE = os.environ.get("FIETJE_TEST_URL", "http://127.0.0.1:8000/"); OUT = sys.argv[1] if len(sys.argv) > 1 else tempfile.gettempdir()
errors, fails = [], []
def check(c, m): print("OK  " if c else "FAIL", m); c or fails.append(m)
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 390, "height": 844})
    pg.on("pageerror", lambda e: errors.append(str(e)))
    # ungültiger / Oktober-Parameter: kein Advent
    for q in ("?advent=quatsch", "?advent=2026-10-01"):
        pg.goto(BASE + q, wait_until="networkidle")
        check(pg.locator("#btn-advent").is_hidden() and "Geburtstag" in pg.inner_text("#slide-home h1"), f"{q}: kein Advent")
    # Archiv nach Saison
    pg.goto(BASE + "?advent=2027-02-01", wait_until="networkidle")
    check(pg.get_attribute("#btn-advent", "hidden") is None, "Feb 2027: Kalender als Archiv erreichbar")
    check("Geburtstag" in pg.inner_text("#slide-home h1"), "Feb 2027: Startseite zurück auf Geburtstag")
    # kaputter localStorage
    for bad in ('null', '{}', '"12"', 'kaputt{'):
        pg.evaluate(f"localStorage.setItem('fietje_advent_2026_opened', {bad!r})")
        pg.goto(BASE + "?advent=2026-12-10", wait_until="networkidle")
        check(pg.locator(".advent-door").count() == 24 and pg.locator(".advent-door.opened").count() == 0, f"localStorage {bad}: Raster ok")
    # Foto-Türchen
    pg.evaluate("ADVENT_DOORS[5] = {type:'foto', team:'fietje', title:'Erinnerung', image:'images/foto-01.jpg', text:'Weißt du noch?'}; window.advent.renderAdventCalendar(); window.app.switchSlide('advent')")
    pg.wait_for_timeout(500)
    pg.click("#advent-door-5"); pg.wait_for_timeout(600)
    ok = pg.evaluate("(() => { const i = document.querySelector('.advent-modal-photo'); return !!i && i.complete && i.naturalWidth > 0; })()")
    check(ok, "Foto-Türchen zeigt Bild")
    check(pg.evaluate("document.activeElement.id") == "advent-modal-close", "Fokus im Modal")
    pg.screenshot(path=f"{OUT}/advent_foto.png")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
    check(not pg.locator("#advent-modal.open").count(), "Escape schließt")
    pg.close()
    # Desktop 900 px: Navigation passt
    pg = b.new_page(viewport={"width": 900, "height": 800})
    pg.goto(BASE + "?advent=2026-12-10", wait_until="networkidle")
    nav = pg.evaluate("(() => { const n=document.getElementById('main-nav').getBoundingClientRect(); const l=document.querySelector('.logo').getBoundingClientRect(); return {right:n.right, left:n.left, logoRight:l.right, W:innerWidth, sw:document.documentElement.scrollWidth}; })()")
    print(nav)
    check(nav["right"] <= nav["W"] and nav["left"] >= nav["logoRight"], "900px: Navigation passt neben Logo")
    pg.screenshot(path=f"{OUT}/advent_900.png")
    b.close()
print("JS-Fehler:", errors or "keine"); sys.exit(1 if fails or errors else 0)

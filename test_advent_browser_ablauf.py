# Browser-Test Adventskalender (Ablauf): python -m http.server 8000 starten, dann python test_advent_browser_ablauf.py
import sys
from playwright.sync_api import sync_playwright
import os, tempfile
BASE = os.environ.get("FIETJE_TEST_URL", "http://127.0.0.1:8000/")
OUT = sys.argv[1] if len(sys.argv) > 1 else tempfile.gettempdir()
errors, fails = [], []
def check(cond, msg):
    (print("OK  ", msg) if cond else (fails.append(msg), print("FAIL", msg)))

with sync_playwright() as p:
    b = p.chromium.launch()
    for vp, w, h in (("phone", 390, 844), ("desktop", 1366, 900)):
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.on("console", lambda m: errors.append(m.text) if m.type == "error" and "firebase" not in m.text.lower() else None)

        # Heute (Oktober): Kalender versteckt, Startseite unverändert
        pg.goto(BASE, wait_until="networkidle")
        check(pg.locator("#btn-advent").is_hidden(), f"{vp}: Oktober – Advent-Button versteckt")
        check("15. Geburtstag" in pg.inner_text("#slide-home h1"), f"{vp}: Oktober – Geburtstags-Startseite")

        # 10.12.: Türchen 1-10 offen, 11 zu
        pg.goto(BASE + "?advent=2026-12-10", wait_until="networkidle")
        check("Adventszeit" in pg.inner_text("#slide-home h1"), f"{vp}: Dezember – Advents-Startseite")
        pg.click("#slide-home .btn-primary"); pg.wait_for_timeout(500)
        check(pg.locator("#slide-advent").is_visible(), f"{vp}: Hero-Button öffnet Kalender")
        check(pg.locator(".advent-door").count() == 24, f"{vp}: 24 Türchen")
        check(pg.locator(".advent-door.locked").count() == 14, f"{vp}: 14 gesperrt am 10.12.")
        check("today" in pg.get_attribute("#advent-door-10", "class"), f"{vp}: Türchen 10 = heute")
        overflow = pg.evaluate("document.documentElement.scrollWidth > window.innerWidth")
        check(not overflow, f"{vp}: kein horizontaler Überlauf")
        pg.screenshot(path=f"{OUT}/advent_{vp}_grid.png", full_page=True)

        # Gesperrtes Türchen öffnet nicht
        pg.click("#advent-door-11", force=True); pg.wait_for_timeout(300)
        check(not pg.locator("#advent-modal.open").count(), f"{vp}: Türchen 11 bleibt zu")

        # Quiz
        pg.click("#advent-door-2"); pg.wait_for_timeout(300)
        check(pg.locator("#advent-modal.open").count() == 1, f"{vp}: Türchen 2 öffnet")
        pg.click(".advent-quiz-option[data-index='1']")
        check("Richtig" in pg.inner_text("#advent-quiz-result"), f"{vp}: Quiz richtig erkannt")
        pg.screenshot(path=f"{OUT}/advent_{vp}_quiz.png")
        pg.click("#advent-modal-close")

        # Spiel-Türchen springt ins Spiel
        pg.click("#advent-door-3"); pg.wait_for_timeout(300)
        pg.click(".advent-play-btn"); pg.wait_for_timeout(600)
        check(pg.locator("#slide-cup-penalty").is_visible(), f"{vp}: Spiel-Türchen startet Elfmeter")

        # Merkt sich geöffnete Türchen
        pg.goto(BASE + "?advent=2026-12-10", wait_until="networkidle")
        check("opened" in pg.get_attribute("#advent-door-2", "class"), f"{vp}: Türchen 2 als geöffnet gemerkt")

        # Heiligabend
        pg.goto(BASE + "?advent=alle", wait_until="networkidle")
        pg.evaluate("window.app.switchSlide('advent')"); pg.wait_for_timeout(500)
        check(pg.locator(".advent-door.locked").count() == 0, f"{vp}: alle offen")
        pg.click("#advent-door-24"); pg.wait_for_timeout(300)
        pg.screenshot(path=f"{OUT}/advent_{vp}_24.png")

        # Burger-Menü (nur Handy)
        if vp == "phone":
            pg.click("#advent-modal-close")
            pg.click("#nav-toggle"); pg.wait_for_timeout(200)
            check(pg.locator("#btn-advent").is_visible(), "phone: Burger-Menü zeigt Advent-Eintrag")
            pg.click("#btn-chat"); pg.wait_for_timeout(500)
            check(pg.locator("#slide-chat").is_visible() and not pg.locator("#main-nav.open").count(), "phone: Menü schließt nach Auswahl")
        pg.close()
    b.close()
print("JS-Fehler:", errors or "keine")
sys.exit(1 if fails or errors else 0)

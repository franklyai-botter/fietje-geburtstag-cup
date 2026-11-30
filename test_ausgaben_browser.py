# Browser-Test Ausgaben-Modell (ausgaben.js): python -m http.server 8000, dann python test_ausgaben_browser.py
# Prüft das Ausgaben-Modell im Browser und macht Bilder. Exit 1 bei Fehlern.
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

import os
BASE = os.environ.get("FIETJE_TEST_URL", "http://127.0.0.1:8000/")
OUT = Path(__file__).resolve().parent / "_vorschau"
OUT.mkdir(exist_ok=True)
fehler, js = [], []

def pruefe(bed, text):
    if not bed:
        fehler.append(text)

with sync_playwright() as p:
    b = p.chromium.launch()
    for name, w, h in (("desktop", 1400, 1000), ("handy", 390, 844)):
        ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2 if name == "handy" else 1)
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: js.append(str(e)))
        pg.goto(BASE + "?advent=2026-12-01", wait_until="networkidle")
        pg.wait_for_timeout(1500)
        aktiv = pg.evaluate("document.querySelector('.slide.active').id")
        pruefe(aktiv == "slide-advent", f"{name}: Start ist {aktiv}, erwartet slide-advent")
        sichtbar = pg.evaluate("[...document.querySelectorAll('#main-nav .nav-btn[data-slide]')].filter(b=>!b.hidden).map(b=>b.dataset.slide)")
        pruefe(sichtbar == ["advent", "chat"], f"{name}: Nav im Advent {sichtbar}")
        pruefe(pg.is_hidden("#erinnerung-band"), f"{name}: Band sichtbar auf aktueller Ausgabe")
        pg.screenshot(path=str(OUT / f"ausgabe-{name}-start.png"))
        if name == "handy":
            pg.click("#nav-toggle")
            pg.wait_for_timeout(300)
        pg.click("#btn-erinnerungen")
        pg.wait_for_timeout(300)
        pruefe(pg.is_visible("#erinnerung-menue"), f"{name}: Menü öffnet nicht")
        pg.screenshot(path=str(OUT / f"ausgabe-{name}-menue.png"))
        pg.click("text=Fietjes 15. Geburtstag")
        pg.wait_for_timeout(900)
        aktiv = pg.evaluate("document.querySelector('.slide.active').id")
        pruefe(aktiv == "slide-home", f"{name}: Erinnerung öffnet {aktiv}")
        pruefe(pg.is_visible("#erinnerung-band"), f"{name}: Band fehlt in der Erinnerung")
        sichtbar = pg.evaluate("[...document.querySelectorAll('#main-nav .nav-btn[data-slide]')].filter(b=>!b.hidden).map(b=>b.dataset.slide)")
        pruefe("gallery" in sichtbar and "advent" not in sichtbar, f"{name}: Nav in der Erinnerung {sichtbar}")
        pg.screenshot(path=str(OUT / f"ausgabe-{name}-geburtstag.png"))
        pg.click(".erinnerung-band-zurueck")
        pg.wait_for_timeout(900)
        aktiv = pg.evaluate("document.querySelector('.slide.active').id")
        pruefe(aktiv == "slide-advent", f"{name}: Zurück landet auf {aktiv}")
        # Vor dem Advent: Geburtstag ist die aktuelle Ausgabe, kein Erinnerungsknopf
        pg.goto(BASE + "?advent=2026-11-20", wait_until="networkidle")
        pg.wait_for_timeout(800)
        aktiv = pg.evaluate("document.querySelector('.slide.active').id")
        pruefe(aktiv == "slide-home", f"{name}: vor dem Advent Start {aktiv}")
        pruefe(pg.query_selector("#btn-erinnerungen") is None, f"{name}: Erinnerungsknopf vor dem Advent")
        ctx.close()
    b.close()

for f in fehler + js:
    print("FEHLER:", f)
print("ok" if not (fehler or js) else f"{len(fehler)+len(js)} Fehler")
sys.exit(1 if (fehler or js) else 0)

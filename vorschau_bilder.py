# Vorschaubilder des Adventskalenders: python -m http.server 8000 starten, dann python vorschau_bilder.py
# Die Bilder landen in _vorschau/ (nicht im Repo). Exit 1, wenn die Seite einen JS-Fehler meldet.
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = os.environ.get("FIETJE_TEST_URL", "http://127.0.0.1:8000/")
OUT = Path(__file__).resolve().parent / "_vorschau"
OUT.mkdir(exist_ok=True)
errors = []

with sync_playwright() as p:
    browser = p.chromium.launch()
    for name, width, height in (("desktop", 1400, 1000), ("handy", 390, 844)):
        ctx = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=2 if name == "handy" else 1)
        page = ctx.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" and "firebase" not in m.text.lower() else None)

        def kalender(datum):
            page.goto(f"{BASE}?advent={datum}", wait_until="networkidle")
            page.evaluate("window.app.switchSlide('advent')")
            page.wait_for_timeout(5000)  # Konfetti der Startseite abklingen lassen

        # 1.12.: nur Türchen 1 offen
        kalender("2026-12-01")
        page.screenshot(path=str(OUT / f"{name}-01-dezember.png"), full_page=True)

        # 10.12.: einige Türchen schon geöffnet (mit Vorschaubild)
        kalender("2026-12-10")
        page.evaluate("localStorage.setItem('fietje_advent_2026_opened', JSON.stringify([1, 2, 4, 6, 7, 9]))")
        kalender("2026-12-10")
        page.screenshot(path=str(OUT / f"{name}-10-dezember.png"), full_page=True)

        # Foto-Fenster: einmal mit Quiz-Zusatz, einmal mit Spiel
        for tag in (6, 2):
            page.click(f"#advent-door-{tag}")
            page.wait_for_function("(() => { const i = document.querySelector('.advent-modal-photo'); return i && i.complete && i.naturalWidth > 0; })()")
            page.wait_for_timeout(6000)  # Konfetti abklingen lassen
            page.screenshot(path=str(OUT / f"{name}-tuer-{tag:02d}-offen.png"))
            page.click("#advent-modal-close")

        # Verschlossenes Türchen: Hinweis
        page.click("#advent-door-18", force=True)
        page.wait_for_timeout(400)
        page.screenshot(path=str(OUT / f"{name}-verschlossen-hinweis.png"))
        ctx.close()
    browser.close()

print("JS-Fehler:", errors or "keine")
print("Bilder:", OUT)
sys.exit(1 if errors else 0)

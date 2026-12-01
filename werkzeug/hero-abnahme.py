"""Abnahme des Hero-Headers an der laufenden Seite: Bildschirmfotos je Ansicht und eine Übersicht als HTML.

    python werkzeug/hero-abnahme.py <adresse> <zielordner> [übersicht.html]

Je Fenstergröße (Desktop 1440 und 1920, Handy 390) und je Ansicht (links, frontal, rechts), vergrößert auf die Figur:
Foto, Mausspur mitten über dem Gesicht, voller Helm, dazu das 50-%-Mischbild aus Foto- und Helm-Aufnahme derselben
Bühne (gleiche Lage, gleicher Ausschnitt). Geprüft und ausgegeben wird außerdem:
- die Seite lädt die aktuelle figuren.json (Ausrichtungswerte gleich der Datei im Repo) und die Bilder daraus;
- die Mütze samt Bommel liegt ganz im Fenster (aus Helmmaske und Lage der Bühne gerechnet).
Braucht playwright und Pillow. Exit 1, wenn eine Prüfung scheitert.
"""
import base64, io, json, sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

BASE = sys.argv[1]
ZIEL = Path(sys.argv[2]); ZIEL.mkdir(parents=True, exist_ok=True)
HTML = Path(sys.argv[3]) if len(sys.argv) > 3 else None
REPO = Path(__file__).resolve().parent.parent
K = "document.querySelector('[data-hero-kopf]')"
with open(REPO / "images" / "hero" / "figuren.json", encoding="utf-8") as f:
    SOLL = json.load(f)
FIG = SOLL["saetze"]["a"]["figuren"][0]
fehler, zeilen = [], []
# Ansichten mit eigenem Bildpaar (eine Ansicht kann auf das Bildpaar einer anderen zeigen)
ANSICHTEN = [a for a in ("links", "frontal", "rechts") if not any(FIG["ansichten"][a]["foto"] == FIG["ansichten"][b]["foto"] for b in ("links", "frontal", "rechts")[:("links", "frontal", "rechts").index(a)])]


def helm_grenzen(ansicht):
    """Ausdehnung der Helmfigur (mit Mütze und Bommel) im Helmbild, als Anteile: links, oben, rechts der Mütze."""
    v = FIG["ansichten"][ansicht]
    m = Image.open(REPO / "images" / "hero" / f"{v['exo']}-tiefe.webp").convert("RGB").split()[2]
    b, h = m.size
    oben = m.crop((0, 0, b, int(h * 0.45))).point(lambda p: 255 if p > 127 else 0).getbbox()
    return oben[0] / b, oben[1] / h, oben[2] / b


RECHTECK = """(ansicht) => {
  const cfg = window.__kopfFiguren, f = cfg.saetze.a.figuren[0], v = f.ansichten[ansicht], bf = cfg.bilder[v.foto], be = cfg.bilder[v.exo];
  const st = document.querySelector('.kopf-buehne .hero__buehne').getBoundingClientRect(), W = st.width, H = st.height;
  const mobil = matchMedia('(max-width: 991px)').matches, pl = mobil ? f.platz.mobil : f.platz.desktop;
  const L = Math.min(H, W / (mobil ? 0.5 : 1.5));
  const h = L * pl.kopf / v.anker.b, w = h * bf.b / bf.h;
  const r = { x: pl.x * W - v.anker.x * w, y: pl.y * H - v.anker.y * h, w, h };
  const a = v.ausrichtung, s = a.skala, be_w = h * be.b / be.h;
  // Helmbild in Bühnenpixeln: p = cf + d + s (q - ce), Einheit Fotohöhe
  const ex = r.x + (bf.b / bf.h / 2 + a.dx - s * be.b / be.h / 2) * h, ey = r.y + (0.5 + a.dy - s * 0.5) * h;
  return { foto: r, exo: { x: ex, y: ey, w: be_w * s, h: h * s }, anker: v.anker, W, H, oben: st.top, ausrichtung: a, kopf: h * v.anker.kh };
}"""

with sync_playwright() as p:
    b = p.chromium.launch()
    for vp, w, h, mobil in (("desktop-1440", 1440, 900, False), ("desktop-1920", 1920, 1080, False), ("handy-390", 390, 844, True)):
        ctx = b.new_context(viewport={"width": w, "height": h}, has_touch=mobil, is_mobile=mobil, device_scale_factor=2 if mobil else 1)
        pg = ctx.new_page()
        meldungen, abrufe = [], []
        pg.on("pageerror", lambda e: meldungen.append(str(e)))
        pg.on("console", lambda m: meldungen.append(m.text) if m.type == "error" and "firebase" not in m.text.lower() else None)
        pg.on("response", lambda r: abrufe.append((r.status, r.url)) if "/images/hero/" in r.url else None)
        pg.goto(BASE + "?advent=2026-12-10", wait_until="networkidle")
        pg.wait_for_function(f"{K}.heroKopf && true")
        modus = pg.evaluate(f"{K}.heroKopf.bereit")
        print(vp, "Bühne", modus, flush=True)
        pg.evaluate(f"{K}.heroKopf.komplett.then(() => 1)")
        print(vp, "alle Ansichten geladen", flush=True)
        pg.wait_for_function("document.querySelector('.kopf-buehne').classList.contains('hero--gedeckt')", timeout=30000)
        # lädt die Seite den aktuellen Stand?
        ist = pg.evaluate("fetch('images/hero/figuren.json', {cache: 'no-cache'}).then(r => r.json()).then(j => (window.__kopfFiguren = j))")
        gleich = ist == SOLL
        if not gleich: fehler.append(f"{vp}: figuren.json der Seite weicht vom Repo ab")
        schlecht = [u for s, u in abrufe if s >= 400]
        if schlecht: fehler.append(f"{vp}: Abrufe gescheitert {schlecht}")
        namen = sorted({u.rsplit('/', 1)[-1].split('?')[0] for s, u in abrufe})
        zeilen.append(f"<h2>{vp} ({w} × {h}, Bühne {modus})</h2><p class=klein>figuren.json der Seite gleich Repo: {'ja' if gleich else 'NEIN'} · geladene Dateien: {', '.join(namen)}</p>")
        pg.wait_for_timeout(5500)   # Konfetti der Startseite abklingen lassen
        for ansicht in ANSICHTEN:
            pg.evaluate(f"{K}.heroKopf.test({{auto:false, zeitHalt:true, ansicht:'{ansicht}', band:[-9,-9]}})")
            print(vp, ansicht, "...", flush=True)
            pg.wait_for_function(f"{K}.dataset.ansicht === '{ansicht}'", timeout=40000); pg.wait_for_timeout(1800)
            g = pg.evaluate(RECHTECK, ansicht)
            # Ausschnitt: von über der Mütze bis unter die Schultern, um die Kopfmitte
            kx, kh = g["foto"]["x"] + g["anker"]["x"] * g["foto"]["w"], g["kopf"]
            sch = g["foto"]["y"] + g["anker"]["oben"] * g["foto"]["h"]
            x0, x1 = max(0, kx - 1.25 * kh), min(g["W"], kx + 1.25 * kh)
            y0, y1 = max(0, g["oben"] + sch - 0.62 * kh), min(h, g["oben"] + sch + 1.55 * kh)
            clip = {"x": x0, "y": y0, "width": x1 - x0, "height": y1 - y0}
            schuss = lambda: Image.open(io.BytesIO(pg.screenshot(clip=clip))).convert("RGB")
            foto = schuss()
            # Mausspur mitten über dem Gesicht (echte Zeiger- bzw. Fingerbewegung, Ansicht bleibt festgehalten)
            pg.evaluate(f"{K}.heroKopf.test({{auto:false, ansicht:'{ansicht}', band:[-9,-9]}})")
            ax, ay = kx - 0.42 * kh, g["oben"] + sch + 0.55 * kh
            if mobil:
                cdp = ctx.new_cdp_session(pg)
                cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": ax, "y": ay}]})
                for i in range(1, 22):
                    cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": ax + 0.04 * kh * i, "y": ay + 0.004 * kh * i}]}); pg.wait_for_timeout(18)
                spur = schuss()
                cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
            else:
                pg.mouse.move(ax, ay)
                for i in range(1, 22):
                    pg.mouse.move(ax + 0.04 * kh * i, ay + 0.004 * kh * i, steps=2); pg.wait_for_timeout(18)
                spur = schuss()
                pg.mouse.move(5, h - 5)
            pg.evaluate(f"{K}.heroKopf.test({{auto:false, zeitHalt:true, ansicht:'{ansicht}', band:[-9,-9], kraft:1}})"); pg.wait_for_timeout(2500)
            helm = schuss()
            misch = Image.blend(foto, helm, 0.5)
            # Bommel im Fenster?
            l, o, r = helm_grenzen(ansicht)
            mx0, mx1, my0 = g["exo"]["x"] + l * g["exo"]["w"], g["exo"]["x"] + r * g["exo"]["w"], g["oben"] + g["exo"]["y"] + o * g["exo"]["h"]
            # ... und in der Fläche des Fotos (nur dort zeichnet der Kern den Helm)
            im_foto = mx0 >= g["foto"]["x"] - 1 and mx1 <= g["foto"]["x"] + g["foto"]["w"] + 1 and my0 >= g["oben"] + g["foto"]["y"] - 1
            im_fenster = mx0 >= 0 and mx1 <= w and my0 >= 0
            if not (im_foto and im_fenster): fehler.append(f"{vp} {ansicht}: Mütze/Bommel angeschnitten (x {mx0:.0f}..{mx1:.0f}, oben {my0:.0f}, Fenster {w})")
            zeile = f"<h3>{ansicht}</h3><p class=klein>Ausrichtung dx {g['ausrichtung']['dx']}, dy {g['ausrichtung']['dy']}, Größe {g['ausrichtung']['skala']} · Mütze mit Bommel von x={mx0:.0f} bis {mx1:.0f} px, oben {my0:.0f} px (Fenster {w} × {h}): {'vollständig sichtbar' if im_foto and im_fenster else 'ANGESCHNITTEN'}</p><div class=reihe>"
            for titel, bild in (("Foto", foto), ("Mausspur", spur), ("Helm", helm), ("Mischbild 50 %", misch)):
                bild.save(ZIEL / f"{vp}-{ansicht}-{titel.split()[0].lower()}.png")
                klein = bild.copy(); klein.thumbnail((560, 760))
                puffer = io.BytesIO(); klein.save(puffer, "JPEG", quality=84)
                zeile += f"<figure><img src='data:image/jpeg;base64,{base64.b64encode(puffer.getvalue()).decode()}' alt='{titel} {ansicht}'><figcaption>{titel}</figcaption></figure>"
            zeilen.append(zeile + "</div>")
            print(vp, ansicht, "ok" if im_foto and im_fenster else "Bommel angeschnitten", f"x {mx0:.0f}..{mx1:.0f} oben {my0:.0f}")
        pg.evaluate(f"{K}.heroKopf.test()")
        if meldungen: fehler.append(f"{vp}: Meldungen {meldungen}")
        ctx.close()
    b.close()

if HTML:
    HTML.write_text("""<!doctype html><html lang=de><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>Abnahme Hero-Header</title>
<style>body{font:15px/1.5 system-ui,sans-serif;margin:24px;background:#10151a;color:#e8edf2}h1{font-size:22px}h2{margin-top:36px;border-top:1px solid #33404d;padding-top:18px}
.klein{color:#a9b6c3;font-size:13px}.reihe{display:flex;flex-wrap:wrap;gap:10px}figure{margin:0}img{display:block;max-width:100%;border-radius:6px}figcaption{font-size:12px;color:#a9b6c3;padding:4px 2px}
.ergebnis{padding:10px 14px;border-radius:8px;background:#17212b}</style>
<h1>Abnahme Hero-Header an der laufenden Seite</h1>
<p class=ergebnis>""" + ("Alle Prüfungen bestanden." if not fehler else "Befunde: " + "; ".join(fehler)) + f" Adresse {BASE}. Je Ansicht: Foto, Mausspur über dem Gesicht, voller Helm, Mischbild 50 % aus Foto- und Helm-Aufnahme derselben Bühne.</p>" + "".join(zeilen), encoding="utf-8")
for f in fehler: print("FEHLER:", f)
sys.exit(1 if fehler else 0)

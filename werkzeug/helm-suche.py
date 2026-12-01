"""Sucht je Ansicht die Helm-Ausrichtung, bei der der Helm Fietjes Kopf umschließt und die Augen hinter dem Visier liegen.

    python -I werkzeug/helm-suche.py werkzeug/hero-fotos.json

Liest images/hero/figuren.json und die Karten (-tiefe, Kanal B = Figur). Sucht über Größe und Lage des Helms
(Verschiebung in Bildhöhen) und bewertet: Anteil des Kopfs (Scheitel bis knapp über dem Kinn), der aus dem Helm
ragt; Lage beider Augen in der Visier-Ellipse; Helm nicht größer als nötig. Gibt die Werte für
exo.<ansicht>.ausrichtung aus (von Hand in hero-fotos.json eintragen, dann `fertig` und `deckung`).
Nur lokal, nur CPU.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

B, H, M = 1600, 1170, 2   # M: Rechenmaßstab (halbe Auflösung reicht)
with open(sys.argv[1], encoding="utf-8") as f:
    K = json.load(f)
ziel = Path(K["ziel_ordner"])
with open(ziel / "figuren.json", encoding="utf-8") as f:
    F = json.load(f)
PL = K["rand_links_px"]
for name, v in F["saetze"]["a"]["figuren"][0]["ansichten"].items():
    z = K["ziel"][name]
    if z.get("wie"):
        continue
    BF, BE = F["bilder"][v["foto"]]["b"], F["bilder"][v["exo"]]["b"]
    ft = np.array(Image.open(ziel / f"{v['foto']}-tiefe.webp").convert("RGB"))
    et = np.array(Image.open(ziel / f"{v['exo']}-tiefe.webp").convert("RGB"))
    b, h = BF // M, H // M
    kopf = cv2.resize(ft[..., 2], (b, h)) > 127
    kopf[int(z["kinn_y"] - 25) // M:] = False
    helm0 = cv2.resize(et[..., 2], (BE // M, h))
    vis = F["bilder"][v["exo"]]["visier"]
    a0 = v["ausrichtung"]
    kx = z["kopf_x"] + PL
    augen = [(kx - z["augen_dx"][0], z["auge_y"]), (kx + z["augen_dx"][1], z["auge_y"])]
    beste = None
    for s in np.arange(a0["skala"] * 0.8, a0["skala"] * 1.3, 0.02):
        for dx in np.arange(a0["dx"] - 0.2, a0["dx"] + 0.2001, 0.01):
            for dy in np.arange(a0["dy"] - 0.08, a0["dy"] + 0.0801, 0.01):
                m = np.array([[s, 0, (BF / H / 2 + dx - s * BE / H / 2) * H], [0, s, (0.5 + dy - s * 0.5) * H]], np.float32)
                vx, vy = m @ np.array([vis["x"] * BE, vis["y"] * H, 1.0])
                rx, ry = vis["rx"] * BE * s, vis["ry"] * H * s
                e = [((x - vx) / rx) ** 2 + ((y - vy) / ry) ** 2 for x, y in augen]
                if max(e) > 0.8:
                    continue
                mk = m.copy(); mk[:, 2] /= M
                helm = cv2.warpAffine(helm0, mk, (b, h), flags=cv2.INTER_NEAREST) > 127
                aus = (kopf & ~helm).sum() / kopf.sum()
                # nichts ragt heraus; Augen mittig und gleich weit von der Visiermitte; Helm nicht größer als nötig
                g = aus * 40 + 0.5 * sum(e) + 1.0 * abs(e[0] - e[1]) + 1.2 * s
                if beste is None or g < beste[0]:
                    beste = (g, s, dx, dy, aus, e)
    if beste is None:
        print(name, "keine Lage gefunden, in der beide Augen im Visier liegen")
        continue
    g, s, dx, dy, aus, e = beste
    print(f'{name}: "ausrichtung": {{"dx": {dx:.4f}, "dy": {dy:.4f}, "skala": {s:.4f}}}   Kopf außerhalb {aus * 100:.1f} %, Augen im Visier (0 = Mitte, 1 = Rand): {e[0]:.2f} / {e[1]:.2f}')

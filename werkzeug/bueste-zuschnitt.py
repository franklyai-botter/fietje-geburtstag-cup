"""Bringt Porträts und das Agentenbild der Scan-Büste auf denselben Bildausschnitt.

Jedes Bild wird über zwei Ankerpunkte (Augen links/rechts, von Hand gemessen, Pixel im
Quellbild) gedreht, skaliert und verschoben, sodass die Augenmitte bei (300, 305) liegt und
der Augenabstand 106 px beträgt. Ziel: 600 x 720 px, WebP, ohne EXIF/Metadaten.
Fehlende Ränder werden gespiegelt oder gestreckt und weichgezeichnet (der Rahmen dunkelt unten ab).

Aufruf: python werkzeug/bueste-zuschnitt.py werkzeug/bueste-zuschnitt.json
Braucht: opencv-python, numpy, Pillow. Arbeitet nur lokal, schickt nichts ins Netz.
"""
import json, math, os, sys
import cv2
import numpy as np
from PIL import Image

B, H = 600, 720
AUGE_X, AUGE_Y, AUGENABSTAND = 300.0, 305.0, 106.0


def lade(pfad):
    # über Pillow, damit WebP und Umlaute im Pfad sicher gehen; EXIF-Drehung anwenden
    from PIL import ImageOps
    bild = ImageOps.exif_transpose(Image.open(pfad)).convert("RGB")
    return cv2.cvtColor(np.array(bild), cv2.COLOR_RGB2BGR)


def zuschnitt(e):
    bild = lade(e["quelle"])
    (lx, ly), (rx, ry) = e["auge_links"], e["auge_rechts"]
    abstand = math.hypot(rx - lx, ry - ly)
    massstab = AUGENABSTAND * e.get("groesse", 1.0) / abstand
    winkel = math.degrees(math.atan2(ry - ly, rx - lx)) if e.get("drehen", True) else 0.0
    mx, my = (lx + rx) / 2, (ly + ry) / 2
    m = cv2.getRotationMatrix2D((mx, my), winkel, massstab)
    m[0, 2] += AUGE_X + e.get("dx", 0) - mx
    m[1, 2] += AUGE_Y + e.get("dy", 0) - my
    # "rand": "strecken" zieht die Randpixel weiter (ruhiger bei Verlaufshintergrund), sonst spiegeln
    rand = cv2.BORDER_REPLICATE if e.get("rand") == "strecken" else cv2.BORDER_REFLECT_101
    interp = cv2.INTER_AREA if massstab < 1 else cv2.INTER_CUBIC
    aus = cv2.warpAffine(bild, m, (B, H), flags=interp, borderMode=rand)
    # Maske des echten Bildinhalts; ergänzte Ränder weichzeichnen
    echt = cv2.warpAffine(np.full(bild.shape[:2], 255, np.uint8), m, (B, H), flags=cv2.INTER_LINEAR, borderValue=0)
    if echt.min() < 255:
        weich = cv2.GaussianBlur(aus, (0, 0), 18)
        a = cv2.GaussianBlur(echt, (0, 0), 6).astype(np.float32)[..., None] / 255.0
        a = np.clip((a - 0.5) * 2, 0, 1)  # Übergang liegt ganz im ergänzten Bereich
        aus = (aus * a + weich * (1 - a)).astype(np.uint8)
    os.makedirs(os.path.dirname(e["ziel"]), exist_ok=True)
    # Neu aus Pixeln aufgebaut: keine EXIF-, XMP- oder ICC-Daten der Quelle
    Image.fromarray(cv2.cvtColor(aus, cv2.COLOR_BGR2RGB)).save(e["ziel"], "WEBP", quality=e.get("qualitaet", 80), method=6)
    print(f'{e["ziel"]}: Maßstab {massstab:.3f}, Drehung {winkel:.1f} Grad, {os.path.getsize(e["ziel"]) // 1024} KB')


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        for eintrag in json.load(f)["bilder"]:
            zuschnitt(eintrag)

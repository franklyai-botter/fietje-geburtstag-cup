"""Scan-Büste, Fietjes Seite: Foto und Agentenbild ohne Rahmen, weich in den Hintergrund.

Für Fietjes Foto gibt es keine Freistellmaske. Statt eines harten Ausschnitts bekommt das
Bild eine weiche Vignette als Alpha (innen deckend, zum Rand hin durchsichtig, unten weich
auslaufend). Kein Modell, kein Download, nur Pillow und numpy; das Foto bleibt lokal.

Aufruf: python werkzeug/bueste-vignette.py <bild.webp> [<bild.webp> ...]
Die Dateien werden an Ort und Stelle mit Alpha neu geschrieben (600 x 720, WebP).
Vorher: python werkzeug/bueste-zuschnitt.py werkzeug/bueste-zuschnitt.json (Foto zuschneiden).
"""
import sys
import numpy as np
from PIL import Image

MITTE = (0.5, 0.48)      # Mitte der Vignette als Anteil von Breite/Höhe (Kopf)
RADIUS = (0.56, 0.60)    # Halbachsen als Anteil von Breite/Höhe
DECKEND_BIS = 0.62       # bis hierhin voll deckend, bei 1.0 durchsichtig
UNTEN = 0.16             # Anteil der Höhe, über den das Bild unten ausläuft


def weich(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def vignette(pfad):
    bild = Image.open(pfad).convert("RGB")
    b, h = bild.size
    x = (np.arange(b, dtype=np.float32) / (b - 1) - MITTE[0]) / RADIUS[0]
    y = (np.arange(h, dtype=np.float32) / (h - 1) - MITTE[1]) / RADIUS[1]
    r = np.sqrt(x[None, :] ** 2 + y[:, None] ** 2)
    alpha = 1 - weich((r - DECKEND_BIS) / (1 - DECKEND_BIS))
    alpha *= weich((1 - np.arange(h, dtype=np.float32) / (h - 1)) / UNTEN)[:, None]
    # auch an den Seiten sicher auf null
    rand = np.minimum(np.arange(b), b - 1 - np.arange(b)).astype(np.float32) / (0.06 * b)
    alpha *= weich(rand)[None, :]
    aus = Image.fromarray(np.dstack([np.array(bild), np.round(alpha * 255).astype(np.uint8)]), "RGBA")
    aus.save(pfad, "WEBP", quality=84, method=6)
    print("Vignette:", pfad, aus.size)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        vignette(p)

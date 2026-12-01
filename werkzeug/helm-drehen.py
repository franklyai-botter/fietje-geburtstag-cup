"""Dreht den NN-Referenzhelm über seine Tiefenkarte, damit sein Winkel zu Fietjes Kopfhaltung passt.

    python -I werkzeug/helm-drehen.py <helm.png> <figurmaske> <ziel.png> --winkel 18 --achse 400 [--tiefe 420]

Gleiches Verfahren wie werkzeug/frontal-ableiten.py (reine Geometrie, kein Bildmodell): Tiefe je Bildpunkt
(Depth Anything V2 Small, lokal) -> Drehung um die Hochachse bei x = --achse -> zeilenweise als Fläche gezeichnet.
Positiver Winkel dreht eine nach links schauende Figur zur Kamera, negativer eine nach rechts schauende.
Die echten Bildpunkte des Helms bleiben erhalten (auch die Aufschrift auf der Wange), Lücken werden aus der
Umgebung gefüllt. Danach glättet werkzeug/helm-abgleich.py die Nahtstellen (SDXL img2img, niedrige Stärke).
Schreibt <ziel.png>, <ziel>-luecken.png und <ziel>-maske.png (Figur).
"""
import argparse
import importlib.util
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HIER = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("hero_fotos", HIER / "hero-fotos.py")
hf = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(hf)


def drehe(rgb, alpha, winkel, achse, tiefe_px, sprung=18.0, rand=10, schliessen=31, karten=None):
    """karten: weitere Felder in Bildgröße (H x W x C), die genauso mitgedreht werden (Tiefen- und Visierkarte)."""
    H, B = alpha.shape
    d = hf.tiefe(rgb.astype(np.uint8))
    fig = alpha > 0.5
    lo, hi = np.percentile(d[fig], 2), np.percentile(d[fig], 99.5)
    Z = (np.clip((d - lo) / (hi - lo + 1e-6), -0.3, 1.0) - 0.5) * tiefe_px
    kern = cv2.erode(fig.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * rand + 1, 2 * rand + 1)))
    _, marken = cv2.distanceTransformWithLabels((kern == 0).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ky, kx = np.nonzero(kern)
    nach = np.zeros(marken.max() + 1, np.float32); nach[marken[ky, kx]] = Z[ky, kx]
    Z = cv2.GaussianBlur(np.where(kern > 0, Z, nach[marken]).astype(np.float32), (0, 0), 3)
    th = np.radians(winkel)
    S = 2
    xg = np.arange(B)[None, :] - achse
    xn = (achse + xg * np.cos(th) + Z * np.sin(th)) * S
    zn = -xg * np.sin(th) + Z * np.cos(th)
    da = alpha > 0.03
    paar = da[:, :-1] & da[:, 1:] & (np.abs(Z[:, 1:] - Z[:, :-1]) < sprung) & (xn[:, 1:] > xn[:, :-1])
    ys, xs = np.nonzero(paar)
    x0, x1 = xn[ys, xs], xn[ys, xs + 1]
    us, vs, ts = [], [], []
    for k in range(0, 14 * S):
        u = np.ceil(x0) + k
        ok = (u <= x1) & (u >= 0) & (u < B * S)
        if not ok.any():
            break
        us.append(u[ok].astype(int)); vs.append(np.nonzero(ok)[0]); ts.append(((u - x0) / (x1 - x0))[ok])
    u = np.concatenate(us); i = np.concatenate(vs); t = np.concatenate(ts)
    yy, xa = ys[i], xs[i]
    tief = zn[yy, xa] * (1 - t) + zn[yy, xa + 1] * t
    if karten is not None:
        rgb = np.concatenate([rgb, karten.astype(np.float32)], axis=2)
    farbe = rgb[yy, xa] * (1 - t)[:, None] + rgb[yy, xa + 1] * t[:, None]
    ordnung = np.argsort(tief)
    bild = np.zeros((H, B * S, rgb.shape[2]), np.float32); voll = np.zeros((H, B * S), np.float32)
    bild[yy[ordnung], u[ordnung]] = farbe[ordnung]; voll[yy[ordnung], u[ordnung]] = 1
    bild = cv2.resize(bild, (B, H), interpolation=cv2.INTER_AREA); voll = cv2.resize(voll, (B, H), interpolation=cv2.INTER_AREA)
    innen = cv2.morphologyEx((voll > 0.5).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (schliessen, schliessen)))
    loch = ((innen > 0) & (voll < 0.6)).astype(np.uint8)
    alle = np.clip(bild / np.maximum(voll, 0.3)[..., None], 0, 255).astype(np.uint8)
    alle[(innen == 0) & (voll < 0.3)] = np.median(alle[voll > 0.9], axis=0).astype(np.uint8)
    lm = cv2.dilate(loch, np.ones((3, 3), np.uint8))
    bild8 = cv2.inpaint(np.ascontiguousarray(alle[..., :3]), lm, 9, cv2.INPAINT_TELEA)
    figur = cv2.GaussianBlur((innen > 0).astype(np.float32), (0, 0), 1.0)
    if karten is not None:
        k8 = np.dstack([cv2.inpaint(np.ascontiguousarray(alle[..., c]), lm, 5, cv2.INPAINT_TELEA) for c in range(3, alle.shape[2])])
        return bild8, figur, loch, k8
    return bild8, figur, loch


def main():
    a = argparse.ArgumentParser()
    a.add_argument("helm"); a.add_argument("maske"); a.add_argument("ziel")
    a.add_argument("--winkel", type=float, required=True)
    a.add_argument("--achse", type=float, required=True)
    a.add_argument("--tiefe", type=float, default=420.0)
    a.add_argument("--visier")   # Visierkarte der Quelle (R Blende, G Glanz): wird mitgedreht
    x = a.parse_args()
    rgb = np.array(Image.open(x.helm).convert("RGB")).astype(np.float32)
    m = Image.open(x.maske)
    m = m.split()[2] if m.mode in ("RGB", "RGBA") else m.convert("L")   # -tiefe-Karte: Kanal B = Figur
    alpha = np.array(m.resize((rgb.shape[1], rgb.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    grund = np.median(rgb[alpha < 0.02], axis=0)
    gr = (rgb.shape[1], rgb.shape[0])
    tk = np.array(Image.open(x.maske).convert("RGB").resize(gr, Image.BICUBIC))
    karten = tk[..., :2]
    if x.visier:
        karten = np.dstack([karten, np.array(Image.open(x.visier).convert("RGB").resize(gr, Image.BICUBIC))[..., :2]])
    bild, figur, loch, k8 = drehe(rgb, alpha, x.winkel, x.achse, x.tiefe, karten=karten)
    aus = bild * figur[..., None] + grund * (1 - figur[..., None])
    ziel = Path(x.ziel)
    Image.fromarray(np.round(aus).astype(np.uint8)).save(ziel)
    Image.fromarray((loch * 255).astype(np.uint8)).save(ziel.with_name(ziel.stem + "-luecken.png"))
    Image.fromarray(np.round(figur * 255).astype(np.uint8)).save(ziel.with_name(ziel.stem + "-maske.png"))
    fm = np.round(figur * 255).astype(np.uint8)
    # mitgedrehte Karten: -tiefe (R Tiefe, G Hof, B Figur) und -visier (R Blende, G Glanz), nur innerhalb der Figur
    weit = cv2.GaussianBlur(cv2.dilate(fm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))).astype(np.float32) / 255, (0, 0), 14)   # Hof nur um die Figur
    Image.fromarray(np.dstack([k8[..., 0] * (fm > 20), np.round(k8[..., 1] * weit), fm]).astype(np.uint8)).save(ziel.with_name(ziel.stem + "-tiefe.png"))
    if x.visier:
        v = np.dstack([k8[..., 2], k8[..., 3], np.zeros_like(fm)]) * (fm > 127)[..., None]
        Image.fromarray(v.astype(np.uint8)).save(ziel.with_name(ziel.stem + "-visier.png"))
    print(f"{ziel.name}: Winkel {x.winkel} Grad um x={x.achse}, Lücken {loch.mean() * 100:.2f} %")


if __name__ == "__main__":
    main()

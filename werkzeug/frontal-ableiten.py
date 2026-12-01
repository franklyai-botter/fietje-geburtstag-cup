"""Leitet die Frontansicht aus Fietjes echtem Seitenfoto ab: Der Kopf wird über die Tiefenkarte zur Kamera gedreht.

    python -I werkzeug/frontal-ableiten.py werkzeug/hero-fotos.json <arbeitsordner> [--winkel 20] [--tiefe 330]

Eingang: <arbeit>/links-basis.png und links-alpha.png (aus `hero-fotos.py basis`).
Verfahren (ohne Bildmodell, nur Geometrie): Tiefe je Bildpunkt (Depth Anything V2 Small, lokal) -> Punktwolke ->
Drehung um die Hochachse durch die Kopfmitte -> zurück ins Bild (nächster Punkt gewinnt). Es bleiben also die
echten Bildpunkte des Fotos stehen, nur verschoben; Lücken an der abgewandten Wange werden aus der Umgebung gefüllt
(OpenCV-Inpainting). Ausgang: <arbeit>/frontal-basis.png, frontal-alpha.png, frontal-zone.png in derselben
Bildgeometrie wie die Seitenansicht (gleiches Licht, gleicher Ausschnitt). Der Feinabgleich (elfenkragen.py
--abgleich) glättet danach die Nahtstellen mit niedriger Stärke.
"""
import argparse
import importlib.util
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HIER = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("hero_fotos", HIER / "hero-fotos.py")
hf = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(hf)
B, H = hf.B, hf.H


def kopf_ziel(voll, z):
    m = np.zeros(voll.shape, bool)
    m[int(z["scheitel_y"] + 250):int(z["kinn_y"]), int(z["kopf_x"] - 150):int(z["kopf_x"] + 150)] = True
    return m


def main():
    a = argparse.ArgumentParser()
    a.add_argument("konfig"); a.add_argument("arbeit")
    a.add_argument("--winkel", type=float)   # Grad, um die der Kopf zur Kamera gedreht wird
    a.add_argument("--tiefe", type=float)   # Tiefe des Kopfs in Pixeln (Nasenspitze bis Hinterkopf-Rand)
    a.add_argument("--name", default="frontal")
    a.add_argument("--sprung", type=float, default=14.0)   # Tiefensprung zwischen Nachbarpunkten, über den nicht gespannt wird
    a.add_argument("--schliessen", type=int, default=31)
    a.add_argument("--rand", type=int, default=14)          # Breite des Randstreifens, in dem die Tiefe von innen übernommen wird
    x = a.parse_args()
    arbeit = Path(x.arbeit)
    with open(x.konfig, encoding="utf-8") as f:
        K = json.load(f)
    q = K["quellen"].get(x.name) or {}
    if x.winkel is None: x.winkel = q.get("winkel", 20.0)
    if x.tiefe is None: x.tiefe = q.get("tiefe", 330.0)
    z = K["ziel"][q.get("abgeleitet_von", "links")]
    grund = np.array(hf.hex_rgb(K["grund"]), np.float32)
    von = q.get("abgeleitet_von", "links")
    rgb = np.array(Image.open(arbeit / f"{von}-basis.png").convert("RGB")).astype(np.float32)
    alpha = np.array(Image.open(arbeit / f"{von}-alpha.png").convert("L")).astype(np.float32) / 255
    d = hf.tiefe(rgb.astype(np.uint8))
    fig = alpha > 0.5
    kopf = fig.copy(); kopf[int(z["kinn_y"]):] = False
    lo, hi = np.percentile(d[kopf], 2), np.percentile(d[kopf], 99.5)
    Z = (np.clip((d - lo) / (hi - lo + 1e-6), -0.3, 1.0) - 0.5) * x.tiefe
    # Am Umriss fällt die Tiefenkarte zum Hintergrund ab; der Rand würde beim Drehen abreißen. Deshalb gilt im
    # Randstreifen die Tiefe des nächsten Punkts weiter innen.
    kern = cv2.erode((alpha > 0.5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * x.rand + 1, 2 * x.rand + 1)))
    _, marken = cv2.distanceTransformWithLabels((kern == 0).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ky, kx = np.nonzero(kern)
    nachschlag = np.zeros(marken.max() + 1, np.float32)
    nachschlag[marken[ky, kx]] = Z[ky, kx]
    Z = np.where(kern > 0, Z, nachschlag[marken])
    Z = cv2.GaussianBlur(Z.astype(np.float32), (0, 0), 3)
    th = np.radians(x.winkel)
    # Die Drehung um die Hochachse verschiebt jeden Punkt nur in seiner Zeile. Deshalb zeilenweise als Fläche
    # zeichnen: je zwei Nachbarpunkte spannen ein Stück auf, das im Ziel linear gefüllt wird (die abgewandte Wange
    # wird so gedehnt statt gelöchert). Über Tiefensprünge (Haarkante, Ohr) wird nicht gespannt; was dort frei wird,
    # ist eine echte Lücke. Bei Überdeckung gewinnt der nähere Punkt.
    S = 2
    xg = np.arange(B)[None, :] - z["kopf_x"]
    xn = (z["kopf_x"] + xg * np.cos(th) + Z * np.sin(th)) * S
    zn = -xg * np.sin(th) + Z * np.cos(th)
    da = alpha > 0.03
    paar = da[:, :-1] & da[:, 1:] & (np.abs(Z[:, 1:] - Z[:, :-1]) < x.sprung) & (xn[:, 1:] > xn[:, :-1])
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
    farbe = rgb[yy, xa] * (1 - t)[:, None] + rgb[yy, xa + 1] * t[:, None]
    al = alpha[yy, xa] * (1 - t) + alpha[yy, xa + 1] * t
    ordnung = np.argsort(tief)
    bild = np.zeros((H, B * S, 3), np.float32); deck = np.zeros((H, B * S), np.float32); voll = np.zeros((H, B * S), np.float32)
    bild[yy[ordnung], u[ordnung]] = farbe[ordnung]; deck[yy[ordnung], u[ordnung]] = al[ordnung]; voll[yy[ordnung], u[ordnung]] = 1
    bild = cv2.resize(bild, (B, H), interpolation=cv2.INTER_AREA); deck = cv2.resize(deck, (B, H), interpolation=cv2.INTER_AREA)
    voll = cv2.resize(voll, (B, H), interpolation=cv2.INTER_AREA)
    # Lücken im Inneren der Figur: aus der Umgebung füllen (OpenCV), Rand außen bleibt Grund
    innen = cv2.morphologyEx((voll > 0.5).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (x.schliessen, x.schliessen)))
    loch = ((innen > 0) & (voll < 0.6)).astype(np.uint8)
    bild8 = np.clip(bild / np.maximum(voll, 0.3)[..., None], 0, 255).astype(np.uint8)
    # außerhalb der Figur vor dem Füllen eine neutrale Hautfarbe statt Schwarz, sonst zieht die Füllung Dunkel hinein
    mittel = np.median(bild8[(voll > 0.9) & kopf_ziel(voll, z)], axis=0) if ((voll > 0.9) & kopf_ziel(voll, z)).any() else np.array([150, 120, 100])
    bild8[(innen == 0) & (voll < 0.3)] = mittel.astype(np.uint8)
    bild8 = cv2.inpaint(bild8, cv2.dilate(loch, np.ones((3, 3), np.uint8)), 9, cv2.INPAINT_TELEA)
    for x0, y0, x1, y1 in q.get("ausbessern") or []:
        # dunkle Reste der Drehung (Schattenkante, die unter dem Kinn stehen bleibt) aus der Umgebung füllen
        teil = bild8[y0:y1, x0:x1]
        dunkel = (teil @ np.array([0.299, 0.587, 0.114]) < q.get("ausbessern_unter", 90)).astype(np.uint8)
        bild8[y0:y1, x0:x1] = cv2.inpaint(teil, cv2.dilate(dunkel, np.ones((5, 5), np.uint8)), 5, cv2.INPAINT_TELEA)
    alpha_n = np.where(loch > 0, 1.0, deck / np.maximum(voll, 0.3)) * (innen > 0)
    alpha_n = np.clip(cv2.GaussianBlur(alpha_n.astype(np.float32), (0, 0), 1.0), 0, 1)
    aus = bild8 * alpha_n[..., None] + grund * (1 - alpha_n[..., None])
    Image.fromarray(np.round(aus).astype(np.uint8)).save(arbeit / f"{x.name}-basis.png")
    Image.fromarray(np.round(alpha_n * 255).astype(np.uint8)).save(arbeit / f"{x.name}-alpha.png")
    Image.fromarray((loch * 255).astype(np.uint8)).save(arbeit / f"{x.name}-luecken.png")
    zone = hf.zone_maske(q["kinnlinie"]) if q.get("kinnlinie") else np.zeros((H, B), np.uint8)
    Image.fromarray(zone).save(arbeit / f"{x.name}-zone.png")
    print(f"{x.name}: Winkel {x.winkel} Grad, Tiefe {x.tiefe} px, Lücken {loch.mean() * 100:.2f} % der Fläche")


if __name__ == "__main__":
    main()

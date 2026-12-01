"""Fietjes Fotos für den Hero-Header (Hero-Kern in kern/, Bilder in images/hero/).

Drei Stufen, alles lokal, kein Foto verlässt den Rechner:

  python -I werkzeug/hero-fotos.py basis  werkzeug/hero-fotos.json <arbeitsordner>
      Stellt die Person aus dem Quellfoto frei (BiRefNet-portrait, ONNX, CPU) und setzt den Kopf
      in die Bildgeometrie des Hero-Kerns (1600 x 1170, Scheitel/Kinn/Kopfmitte wie bei den
      Vorlagen-Fotos). Schreibt <ansicht>-basis.png, <ansicht>-alpha.png und <ansicht>-zone.png
      (Kragenzone = alles unterhalb der Kinnlinie; nur dort malt elfenkragen.py).

  <bild-lokal>/.venv/Scripts/python werkzeug/elfenkragen.py ...      (Stufe dazwischen, GPU)

  python -I werkzeug/hero-fotos.py fertig werkzeug/hero-fotos.json <arbeitsordner>
      Nimmt je Ansicht das gewählte Bild mit Kragen (<ansicht>-kragen.png), stellt es neu frei,
      rechnet die Tiefenkarte (Depth Anything V2 Small, ONNX, CPU) und schreibt
      images/hero/fietje-<ansicht>-{1600,1000,640}.webp, -tiefe.webp (R Tiefe, G Hof, B Figur),
      -hof.webp (Alpha fürs Standbild), dazu die Exo-Bilder und images/hero/figuren.json.
      "rechts" ist die gespiegelte Linksansicht (dasselbe echte Foto).

Modelle (einmalig geladen, liegen in ~/.cache/funnel-modelle/):
  birefnet-portrait.onnx       huggingface.co/onnx-community/BiRefNet-portrait-ONNX   (MIT)
  depth-anything-v2-small.onnx huggingface.co/onnx-community/depth-anything-v2-small  (Apache-2.0)
Braucht numpy, opencv-python, Pillow, onnxruntime, pillow-heif (nur für HEIC-Quellen).
"""
import json
import os
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps

MODELLE = Path.home() / ".cache" / "funnel-modelle"
B, H = 1600, 1170
MEAN = np.array([0.485, 0.456, 0.406], np.float32)
STD = np.array([0.229, 0.224, 0.225], np.float32)
_sitzung = {}


def sitzung(name):
    import onnxruntime as ort
    if name not in _sitzung:
        _sitzung[name] = ort.InferenceSession(str(MODELLE / name), providers=["CPUExecutionProvider"])
    return _sitzung[name]


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lade(pfad):
    if str(pfad).lower().endswith(".heic"):
        import pillow_heif
        pillow_heif.register_heif_opener()
    return np.array(ImageOps.exif_transpose(Image.open(pfad)).convert("RGB"))


def freistellen(rgb):
    """Alpha 0..1 der Person (BiRefNet-portrait, Eingang 1024 x 1024)."""
    h, w = rgb.shape[:2]
    x = cv2.resize(rgb, (1024, 1024), interpolation=cv2.INTER_AREA if max(h, w) > 1024 else cv2.INTER_CUBIC).astype(np.float32) / 255
    x = ((x - MEAN) / STD).transpose(2, 0, 1)[None]
    s = sitzung("birefnet-portrait.onnx")
    y = s.run(None, {s.get_inputs()[0].name: x})[0][0, 0]
    a = 1 / (1 + np.exp(-y))
    return cv2.resize(a.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC).clip(0, 1)


def tiefe(rgb):
    """Relative Tiefe 0..1 (hell = nah), Depth Anything V2 Small."""
    h, w = rgb.shape[:2]
    x = cv2.resize(rgb, (518, 518), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    x = ((x - MEAN) / STD).transpose(2, 0, 1)[None]
    s = sitzung("depth-anything-v2-small.onnx")
    d = np.squeeze(s.run(None, {s.get_inputs()[0].name: x})[0]).astype(np.float32)
    d = cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC)
    return (d - d.min()) / (d.max() - d.min() + 1e-6)


def abbildung(q, z):
    """Quelle -> Leinwand: Scheitel und Kinn der Quelle auf Scheitel und Kinn des Ziels, Kopfmitte auf Kopfmitte."""
    s = (z["kinn_y"] - z["scheitel_y"]) / (q["kinn_y"] - q["scheitel_y"])
    return np.array([[s, 0, z["kopf_x"] - q["kopf_x"] * s], [0, s, z["scheitel_y"] - q["scheitel_y"] * s]], np.float32), s


def zone_maske(punkte):
    """Kragenzone: alles unterhalb des Linienzugs (Kinnlinie, von links nach rechts), bis zum unteren Rand."""
    m = np.zeros((H, B), np.uint8)
    p = [(0, punkte[0][1])] + [tuple(x) for x in punkte] + [(B, punkte[-1][1]), (B, H), (0, H)]
    cv2.fillPoly(m, [np.array(p, np.int32)], 255)
    return m


def basis(K, arbeit):
    grund = np.array(hex_rgb(K["grund"]), np.float32)
    for name, q in K["quellen"].items():
        rgb = lade(q["datei"])
        auf = q.get("aufbereitung") or {}
        if auf.get("entrauschen"):   # Handyfoto bei wenig Licht: Farbrauschen glätten (kein Modell, OpenCV)
            rgb = cv2.fastNlMeansDenoisingColored(rgb, None, auf["entrauschen"], auf["entrauschen"], 7, 21)
        x0, y0, x1, y1 = q.get("ausschnitt") or (0, 0, rgb.shape[1], rgb.shape[0])
        a = np.zeros(rgb.shape[:2], np.float32)
        a[y0:y1, x0:x1] = freistellen(rgb[y0:y1, x0:x1])
        m, s = abbildung(q, K["ziel"][name])
        inter = cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4
        bild = cv2.warpAffine(rgb, m, (B, H), flags=inter, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        alpha = cv2.warpAffine(a, m, (B, H), flags=cv2.INTER_LINEAR, borderValue=0)
        if auf.get("schaerfen"):
            bild = np.clip(bild + auf["schaerfen"] * (bild - cv2.GaussianBlur(bild, (0, 0), 2.2)), 0, 255)
        if auf.get("gamma"):
            bild = 255 * (bild / 255) ** auf["gamma"]
        alpha = np.clip((alpha - 0.08) / 0.84, 0, 1)   # Saum etwas einziehen: kein heller Rand auf dem dunklen Grund
        zone = zone_maske(q["kinnlinie"]) if q.get("kinnlinie") else np.zeros((H, B), np.uint8)
        aus = bild * alpha[..., None] + grund * (1 - alpha[..., None])
        Image.fromarray(np.round(aus).astype(np.uint8)).save(arbeit / f"{name}-basis.png")
        Image.fromarray(np.round(alpha * 255).astype(np.uint8)).save(arbeit / f"{name}-alpha.png")
        Image.fromarray(zone).save(arbeit / f"{name}-zone.png")
        print(f"{name}: Quelle {rgb.shape[1]} x {rgb.shape[0]}, Maßstab {s:.3f}")


def hof_karten(alpha):
    """eng (Figur) und hof (weich geweitet, zu den Rändern auslaufend) wie tools/bilder.py der Funnel-Vorlage."""
    fg = (alpha > 0.5).astype(np.uint8)
    eng = np.maximum(cv2.GaussianBlur(fg.astype(np.float32), (0, 0), max(1.5, H * 0.003)), 0)
    r = max(3, int(H * 0.022))
    weit = cv2.dilate(fg, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    hof = np.clip(cv2.GaussianBlur(weit.astype(np.float32), (0, 0), H * 0.016) * 1.15, 0, 1)
    hof = np.maximum(hof, eng)
    kx, ky = max(2, int(B * 0.045)), max(2, int(H * 0.05))
    rx = np.clip(np.minimum(np.arange(B), B - 1 - np.arange(B)) / kx, 0, 1)
    ro = np.clip(np.arange(H) / ky, 0, 1)
    ru = np.clip((H - 1 - np.arange(H)) / (ky * 1.6), 0, 1)
    glatt = lambda a: a * a * (3 - 2 * a)
    return eng, hof * glatt(rx)[None, :] * (glatt(ro) * glatt(ru))[:, None]


def schreibe(feld, ziel, qualitaet=82, modus=None, verlustfrei=False):
    Image.fromarray(feld, modus).save(ziel, "WEBP", quality=qualitaet, method=6, lossless=verlustfrei)


def fertig(K, arbeit):
    ziel = Path(K["ziel_ordner"])
    ziel.mkdir(parents=True, exist_ok=True)
    grund = np.array(hex_rgb(K["grund"]), np.float32)
    register, ansichten = {}, {}
    # Vorlage: Figur aus dem Exo-Ordner (for42-Kalender), deren Helm-Ausrichtung je Ansicht von Hand geprüft ist.
    # Der Helm wird so umgerechnet, dass er auf Fietjes Kopf sitzt wie dort: gleicher Punkt des Helms auf der
    # Kopfmitte (zwischen Scheitel und Kinn), Größe im Verhältnis der Kopfhöhen. Einheit: Bildhöhen.
    with open(Path(K["exo_ordner"]) / "figuren.json", encoding="utf-8") as f:
        E = json.load(f)
    vorlage = E["saetze"][E["satz"]]["figuren"][0]["ansichten"]

    def ausrichtung(name, z):
        v, fein = vorlage[name], K["exo"][name].get("feinjustage") or {}
        af, d = v["anker"], v["ausrichtung"]
        c = np.array([B / H / 2, 0.5])
        p_vor = np.array([af["x"] * B / H, af["oben"] + af["kh"] / 2])
        q = c + (p_vor - c - np.array([d["dx"], d["dy"]])) / d["skala"]
        kh = (z["kinn_y"] - z["scheitel_y"]) / H
        s = d["skala"] * kh / af["kh"] * fein.get("skala", 1)
        p_neu = np.array([z["kopf_x"] / H, z["scheitel_y"] / H + kh / 2])
        dn = p_neu - c - s * (q - c) + np.array([fein.get("dx", 0), fein.get("dy", 0)])
        return {"dx": round(float(dn[0]), 4), "dy": round(float(dn[1]), 4), "skala": round(float(s), 4), "drehung": 0.0, "fest": True}
    for name, z in K["ziel"].items():
        von = z.get("gespiegelt_von")
        rgb = np.array(Image.open(arbeit / f"{von or name}-kragen.png").convert("RGB"))
        if von:
            rgb = rgb[:, ::-1]
            versatz = int(round(z["kopf_x"] - (B - 1 - K["ziel"][von]["kopf_x"])))
            rgb = np.roll(rgb, versatz, axis=1)
            if versatz > 0: rgb[:, :versatz] = grund
            elif versatz < 0: rgb[:, versatz:] = grund
        alpha = freistellen(rgb)
        alpha = np.clip((alpha - 0.06) / 0.88, 0, 1)
        bild = np.round(rgb * alpha[..., None] + grund * (1 - alpha[..., None])).astype(np.uint8)
        eng, hof = hof_karten(alpha)
        t = tiefe(bild)
        vg = t[alpha > 0.5]
        lo, hi = np.percentile(vg, 1), np.percentile(vg, 99.5)
        t = cv2.bilateralFilter(np.clip((t - lo) / (hi - lo + 1e-6), 0, 1).astype(np.float32), 9, 0.08, 7) * eng
        datei = f"fietje-{name}"
        for w in K["breiten"]:
            schreibe(np.array(Image.fromarray(bild).resize((w, round(H * w / B)), Image.LANCZOS)), ziel / f"{datei}-{w}.webp", K.get("qualitaet", 84))
        kb, kh = 640, round(H * 640 / B)
        karte = np.dstack([cv2.resize(c, (kb, kh), interpolation=cv2.INTER_AREA) for c in (t, hof, eng)])
        schreibe(np.round(np.clip(karte, 0, 1) * 255).astype(np.uint8), ziel / f"{datei}-tiefe.webp", verlustfrei=True)
        hb, hh = 480, round(H * 480 / B)
        rgba = np.zeros((hh, hb, 4), np.uint8)
        rgba[..., 3] = np.round(cv2.resize(hof, (hb, hh), interpolation=cv2.INTER_AREA) * 255)
        schreibe(rgba, ziel / f"{datei}-hof.webp", 80, "RGBA")
        register[datei] = {"b": B, "h": H, "breiten": K["breiten"], "grund": K["grund"]}
        kopf = (z["kinn_y"] - z["scheitel_y"]) / H
        fg = alpha > 0.5
        spalten = fg.sum(axis=0).astype(np.float64)
        ansichten[name] = {
            "foto": datei, "exo": K["exo"][name]["bild"], "ausrichtung": ausrichtung(name, z),
            "anker": {"oben": round(z["scheitel_y"] / H, 4), "unten": 1.0,
                      "mx": round(float((spalten * np.arange(B)).sum() / max(1.0, spalten.sum())) / B, 4),
                      "x": round(z["kopf_x"] / B, 4), "y": round(z["scheitel_y"] / H + 0.43 * kopf, 4),
                      "b": round(kopf / 1.45, 4), "kh": round(kopf, 4),
                      "auge": round(z["auge_y"] / H, 4), "schulter": round(z["schulter_y"] / H, 4)}}
        Image.fromarray(bild).save(arbeit / f"{name}-fertig.png")
        Image.fromarray(np.round(alpha * 255).astype(np.uint8)).save(arbeit / f"{name}-fertig-alpha.png")
        print(f"{datei}: Figur {fg.mean() * 100:.1f} % der Fläche")

    # Exo-Bilder: fertig gerechnet von for42-waihnachtskalender/werkzeug/hero-bilder.py (Ordner exo_ordner)
    for e in sorted({v["bild"] for v in K["exo"].values()}):
        for d in sorted(Path(K["exo_ordner"]).glob(e + "-*.webp")):
            shutil.copyfile(d, ziel / d.name)
        register[e] = E["bilder"][e]
    aus = {"_hinweis": "Erzeugt von werkzeug/hero-fotos.py. Nicht von Hand ändern: Bühne und Plätze stehen in werkzeug/hero-fotos.json.",
           "buehne": K["buehne"], "satz": "a",
           "saetze": {"a": {"figuren": [{"id": "fietje", "alt": "", "ebene": 0, "platz": K["platz"], "ansichten": ansichten}]}},
           "bilder": register}
    with open(ziel / "figuren.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(aus, f, ensure_ascii=False, indent=1)
    print(f"{len(register)} Bilder, {sum(os.path.getsize(ziel / d) for d in os.listdir(ziel)) // 1024} KB in {ziel}")


if __name__ == "__main__":
    stufe, konf, arbeit = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    arbeit.mkdir(parents=True, exist_ok=True)
    with open(konf, encoding="utf-8") as f:
        K = json.load(f)
    {"basis": basis, "fertig": fertig}[stufe](K, arbeit)

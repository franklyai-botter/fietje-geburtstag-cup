"""Fietjes Fotos für den Hero-Header (Hero-Kern in kern/, Bilder in images/hero/).

Drei Stufen, alles lokal, kein Foto verlässt den Rechner:

  python -I werkzeug/hero-fotos.py basis  werkzeug/hero-fotos.json <arbeitsordner>
      Stellt die Person aus dem Quellfoto frei (BiRefNet-portrait, ONNX, CPU) und setzt den Kopf
      in die Bildgeometrie des Hero-Kerns (1600 x 1170, Scheitel/Kinn/Kopfmitte wie bei den
      Vorlagen-Fotos). Schreibt <ansicht>-basis.png, <ansicht>-alpha.png und <ansicht>-zone.png
      (Kragenzone = alles unterhalb der Kinnlinie; nur dort malt elfenkragen.py).

  <bild-lokal>/.venv/Scripts/python werkzeug/elfenkragen.py ...      (Stufe dazwischen, GPU)

  python -I werkzeug/hero-fotos.py exo werkzeug/hero-fotos.json <arbeitsordner>
      Helmbilder mit Weihnachtsmütze (Mützen aus werkzeug/muetze-breit.py bzw. bild-lokal) in der erweiterten
      Geometrie: oben 270 px, links rand_links_px, damit Zipfel und Bommel ganz im Bild liegen.

  python -I werkzeug/hero-fotos.py deckung werkzeug/hero-fotos.json <arbeitsordner>
      Deckungsbild je Ansicht (<arbeit>/deckung-<ansicht>.jpg) mit Konturen und Messwerten: Augen im Visier,
      Anteil des Kopfs außerhalb des Helms. Nach `fertig` laufen lassen; Abweichungen über
      exo.<ansicht>.ausrichtung in der Konfiguration korrigieren
      (Werte liefert werkzeug/helm-suche.py).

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
UNTEN_PX = 110     # Höhe, über die die Figur an der Bildunterkante ausläuft
AUSLAUF_PX = 80   # Breite, über die eine am alten Bildrand abgeschnittene Schulter ausläuft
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
        if q.get("abgeleitet_von"):   # kein eigenes Foto: entsteht in werkzeug/frontal-ableiten.py
            continue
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
        if q.get("haut_band"):
            # Kleidung, die bis ans Kinn reicht (dunkle Kapuze): im Band über der Kinnlinie bleibt nur stehen,
            # was hell wie Haut ist; der Rest fällt in die Kragenzone.
            n = q["haut_band"]
            band = zone > 0
            band[:-n] |= zone[n:] > 0
            hell = bild @ np.array([0.299, 0.587, 0.114], np.float32)
            haut = cv2.morphologyEx((hell > q.get("haut_ab", 125)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0
            weg = band & ~haut & (zone == 0)
            zone[weg] = 255
            alpha = np.where(weg, 0, alpha)
        aus = bild * alpha[..., None] + grund * (1 - alpha[..., None])
        Image.fromarray(np.round(aus).astype(np.uint8)).save(arbeit / f"{name}-basis.png")
        Image.fromarray(np.round(alpha * 255).astype(np.uint8)).save(arbeit / f"{name}-alpha.png")
        Image.fromarray(zone).save(arbeit / f"{name}-zone.png")
        print(f"{name}: Quelle {rgb.shape[1]} x {rgb.shape[0]}, Maßstab {s:.3f}")


def hof_karten(alpha, B=B):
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


def exo(K, arbeit):
    """Helmbilder mit Weihnachtsmütze in der erweiterten Geometrie (oben kopfraum_px, links rand_links_px).

    Quelle: die fertigen Helmbilder des for42-Funnels (1600 x 900 samt Karten) und die lokal gemalten Mützen
    (Ausschnitt 950 x 1170, links_px bezogen auf das links erweiterte Bild). Links ist Platz, damit Zipfel und Bommel
    ganz im Bild liegen. Schreibt nach <arbeit>/exo/: Bilder, -tiefe, -hof, -visier und register.json."""
    X = K["exo_bau"]
    quelle = Path(X["funnel"]) / "public" / "bilder"
    with open(Path(X["funnel"]) / "figuren.json", encoding="utf-8") as f:
        FF = json.load(f)
    PL, PO = K["rand_links_px"], X["kopfraum_px"]
    BA, k = B + PL, X["kopfraum_px"] / 900.0
    aus = arbeit / "exo"
    aus.mkdir(parents=True, exist_ok=True)
    register = {}

    def rahmen(feld, fuell):
        """Karte der Quelle (beliebige Auflösung) oben und links im selben Verhältnis erweitern."""
        f = feld.shape[1] / 1600
        o, l = round(PO * f), round(PL * f)
        neu = np.empty((feld.shape[0] + o, feld.shape[1] + l) + feld.shape[2:], feld.dtype)
        neu[...] = fuell
        neu[o:, l:] = feld
        return neu

    for name, m in X["muetzen"].items():
        if K["ziel"][name].get("wie"):
            continue
        datei = K["exo"][name]["bild"]
        ein = dict(FF["bilder"][datei])
        grund = np.array(hex_rgb(ein["grund"]), np.float32)
        if m.get("helm"):
            # vorgedrehter Helm (werkzeug/helm-drehen.py): Bild und mitgedrehte Karten, 1600 x 900
            h0 = Path(m["helm"])
            lade_k = lambda endung, breite: np.array(Image.open(h0.with_name(h0.stem + endung)).convert("RGB").resize((breite, round(breite * 900 / 1600)), Image.LANCZOS))
            bild = rahmen(np.array(Image.open(h0).convert("RGB")), grund.astype(np.uint8))
            tk = rahmen(lade_k("-tiefe.png", 640), 0)
            vk = rahmen(lade_k("-visier.png", 512), 0)
            # Visier-Ellipse neu aus der gedrehten Blende (wie tools/bilder.py der Funnel-Vorlage)
            vv = np.array(Image.open(h0.with_name(h0.stem + "-visier.png")).convert("RGB"))[..., 0] > 60
            ys_, xs_ = np.nonzero(vv)
            ein["visier"] = {"x": (xs_.min() + xs_.max() + 1) / 2 / vv.shape[1], "y": (ys_.min() + ys_.max() + 1) / 2 / vv.shape[0],
                             "rx": (xs_.max() - xs_.min() + 1) / 2 / vv.shape[1], "ry": (ys_.max() - ys_.min() + 1) / 2 / vv.shape[0],
                             "mx": float(xs_.mean()) / vv.shape[1], "my": float(ys_.mean()) / vv.shape[0]}
        else:
            bild = rahmen(np.array(Image.open(quelle / f"{datei}-1600.webp").convert("RGB")), grund.astype(np.uint8))
            tk = rahmen(np.array(Image.open(quelle / f"{datei}-tiefe.webp").convert("RGB")), 0)
            vk = rahmen(np.array(Image.open(quelle / f"{datei}-visier.webp").convert("RGB")), 0)
        teil = np.array(Image.open(m["bild"]).convert("RGB").resize((m["breite_px"], m["hoehe_px"]), Image.LANCZOS))
        bild[0:m["hoehe_px"], m["links_px"]:m["links_px"] + m["breite_px"]] = teil
        # Figur: der Helm ohne Mütze (Maske der Quelle) und alles, was sich im Ausschnitt deutlich vom Grund abhebt
        helm = cv2.resize(tk[..., 2], (BA, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
        abstand = np.linalg.norm(bild.astype(np.float32) - np.array(m["fuellfarbe"], np.float32), axis=2)
        neu = np.zeros((H, BA), np.uint8)
        neu[0:m["hoehe_px"], m["links_px"]:m["links_px"] + m["breite_px"]] = (abstand > 38)[0:m["hoehe_px"], m["links_px"]:m["links_px"] + m["breite_px"]]
        neu = cv2.morphologyEx(neu, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        figur = ((helm > 0.5) | (neu > 0)).astype(np.uint8)
        n, marken, werte, _ = cv2.connectedComponentsWithStats(figur, connectivity=8)
        figur = (marken == 1 + int(np.argmax(werte[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
        n, marken, werte, _ = cv2.connectedComponentsWithStats(1 - figur, connectivity=4)
        for i in range(1, n):
            if werte[i, cv2.CC_STAT_AREA] < 3000:
                figur[marken == i] = 1
        alpha = cv2.GaussianBlur(cv2.erode(figur, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.4)
        alpha = np.maximum(np.clip((alpha - 0.12) / 0.76, 0, 1), helm)
        # Die Quelle schneidet die Schulter am alten linken Bildrand ab; diese Kante liegt jetzt mitten im Bild.
        # Unterhalb des Helms läuft die Figur dort weich aus (oben nicht: da liegen Zipfel und Bommel).
        auslauf = np.ones((H, BA), np.float32)
        auslauf[int(H * X.get("schulter_ab", 0.6)):] = np.clip((np.arange(BA) - PL) / AUSLAUF_PX, 0, 1)[None, :]
        auslauf = auslauf * np.clip((H - 1 - np.arange(H)) / UNTEN_PX, 0, 1)[:, None].astype(np.float32)   # unten weich (Handy: Bildunterkante sichtbar)
        alpha = alpha * auslauf
        bild = np.round(bild * alpha[..., None] + grund * (1 - alpha[..., None])).astype(np.uint8)
        # -tiefe: R Tiefe und G Hof in die neuen Teile fortsetzen, B Figur
        th, tb = tk.shape[:2]
        maske = cv2.resize(alpha, (tb, th), interpolation=cv2.INTER_AREA)
        fehlt = ((maske > 0.5) & (tk[..., 2] < 128)).astype(np.uint8)
        if fehlt.any():
            tk[..., 0] = cv2.inpaint(tk[..., 0], fehlt, 9, cv2.INPAINT_TELEA)
        _, hof = hof_karten(alpha, BA)
        hof = hof * auslauf
        tk[..., 1] = np.maximum(tk[..., 1], np.round(cv2.resize(hof, (tb, th), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8))
        tk[..., 1] = np.round(tk[..., 1] * cv2.resize(auslauf, (tb, th), interpolation=cv2.INTER_AREA)).astype(np.uint8)
        tk[..., 2] = np.round(maske * 255).astype(np.uint8)
        # -visier: nur wo noch dunkles Glas ist (die Mütze verdeckt oben einen Teil)
        vh, vb = vk.shape[:2]
        klein = cv2.resize(bild, (vb, vh), interpolation=cv2.INTER_AREA).astype(np.float32)
        glas = (klein.max(axis=2) < 70) | (vk[..., 1] > 40)
        rot = (klein[..., 0] > 90) & (klein[..., 0] > klein[..., 1] * 1.6)
        frei = np.clip((cv2.GaussianBlur((glas & ~rot).astype(np.float32), (0, 0), 2.2) - 0.35) / 0.4, 0, 1)
        vk = np.round(vk * frei[..., None]).astype(np.uint8)
        breiten = [round(w * BA / B) for w in K["breiten"]]
        for w in breiten:
            schreibe(np.array(Image.fromarray(bild).resize((w, round(H * w / BA)), Image.LANCZOS)), aus / f"{datei}-{w}.webp", K.get("qualitaet", 84))
        schreibe(tk, aus / f"{datei}-tiefe.webp", verlustfrei=True)
        hb, hh = round(480 * BA / B), round(H * 480 / B)
        rgba = np.zeros((hh, hb, 4), np.uint8)
        rgba[..., 3] = np.round(cv2.resize(hof, (hb, hh), interpolation=cv2.INTER_AREA) * 255)
        schreibe(rgba, aus / f"{datei}-hof.webp", 80, "RGBA")
        schreibe(vk, aus / f"{datei}-visier.webp", 88)
        v = ein["visier"]
        vis = {"x": round((v["x"] * B + PL) / BA, 4), "y": round((v["y"] + k) / (1 + k), 4), "rx": round(v["rx"] * B / BA, 4), "ry": round(v["ry"] / (1 + k), 4),
               "mx": round((v["mx"] * B + PL) / BA, 4), "my": round((v["my"] + k) / (1 + k), 4)}
        register[datei] = {"b": BA, "h": H, "breiten": breiten, "grund": ein["grund"], "visier": vis, "licht": ein["licht"]}
        Image.fromarray(bild).save(aus / f"{datei}.png")
        xs = np.nonzero((alpha > 0.5).any(axis=0))[0]
        print(f"{datei}: {BA} x {H}, Figur von x={xs.min()} bis {xs.max()} (Abstand zum linken Rand {xs.min()} px)")
    with open(aus / "register.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(register, f, ensure_ascii=False, indent=1)


def fertig(K, arbeit):
    ziel = Path(K["ziel_ordner"])
    ziel.mkdir(parents=True, exist_ok=True)
    vorhanden = set(ziel.glob("*.webp"))   # alte Bilder erst am Ende entfernen: bricht der Lauf ab, bleibt der alte Stand ganz
    grund = np.array(hex_rgb(K["grund"]), np.float32)
    PL = K["rand_links_px"]
    BA = B + PL
    breiten = [round(w * BA / B) for w in K["breiten"]]
    register, ansichten = {}, {}
    # Stand im Dateinamen: Bilder und figuren.json gehören zusammen (Anker, Ausrichtung). Mit neuem Namen kann kein
    # Browser alte Bilder mit neuen Werten mischen, egal wie der Server cachen lässt.
    import time
    stand = time.strftime("%m%d%H%M")
    for name, z in K["ziel"].items():
        if z.get("wie"):
            continue
        von = z.get("gespiegelt_von")
        rgb = np.array(Image.open(arbeit / f"{von or name}-kragen.png").convert("RGB"))
        for x0, y0, x1, y1 in z.get("ausbessern") or []:
            # kleine dunkle Reste der Drehung (Schattenkante unter dem Kinn) aus der Umgebung füllen, kein Bildmodell
            teil = rgb[y0:y1, x0:x1]
            dunkel = (teil @ np.array([0.299, 0.587, 0.114]) < z.get("ausbessern_unter", 105)).astype(np.uint8)
            rgb[y0:y1, x0:x1] = cv2.inpaint(teil, cv2.dilate(dunkel, np.ones((5, 5), np.uint8)), 5, cv2.INPAINT_TELEA)
        auslauf = np.clip(np.arange(B) / AUSLAUF_PX, 0, 1).astype(np.float32)
        if von:
            rgb = rgb[:, ::-1]; auslauf = auslauf[::-1]
            versatz = int(round(z["kopf_x"] - (B - 1 - K["ziel"][von]["kopf_x"])))
            rgb = np.roll(rgb, versatz, axis=1); auslauf = np.roll(auslauf, versatz)
            if versatz > 0: rgb[:, :versatz] = grund; auslauf[:versatz] = 0
            elif versatz < 0: rgb[:, versatz:] = grund; auslauf[versatz:] = 0
        alpha = freistellen(rgb)
        alpha = np.clip((alpha - 0.06) / 0.88, 0, 1)
        # am alten linken Bildrand endet die Schulter: weich auslaufen lassen (die Kante liegt nach dem Erweitern im Bild)
        alpha = alpha * auslauf[None, :] * np.clip((H - 1 - np.arange(H)) / UNTEN_PX, 0, 1)[:, None].astype(np.float32)
        bild = np.round(rgb * alpha[..., None] + grund * (1 - alpha[..., None])).astype(np.uint8)
        t = tiefe(bild)
        vg = t[alpha > 0.5]
        lo, hi = np.percentile(vg, 1), np.percentile(vg, 99.5)
        t = np.clip((t - lo) / (hi - lo + 1e-6), 0, 1).astype(np.float32)
        # links um rand_links_px erweitern: dieselbe Fläche wie beim Helm, damit Zipfel und Bommel der Mütze Platz haben
        # (der Kern zeichnet den Helm nur innerhalb der Fläche des Fotos)
        rand = np.empty((H, PL, 3), np.uint8); rand[...] = np.round(grund)
        bild = np.concatenate([rand, bild], axis=1)
        alpha = np.concatenate([np.zeros((H, PL), np.float32), alpha], axis=1)
        t = np.concatenate([np.zeros((H, PL), np.float32), t], axis=1)
        eng, hof = hof_karten(alpha, BA)
        t = cv2.bilateralFilter(t, 9, 0.08, 7) * eng
        datei = f"fietje-{name}-{stand}"
        if K["buehne"].get("frei"):
            eng = alpha   # freistehend: Kanal B ist die weiche Freistellmaske selbst (Haarkante), nicht ihre harte Fassung
        for w in breiten:
            schreibe(np.array(Image.fromarray(bild).resize((w, round(H * w / BA)), Image.LANCZOS)), ziel / f"{datei}-{w}.webp", K.get("qualitaet", 84))
        kb, kh = round(K.get("karte_px", 960) * BA / B), round(H * K.get("karte_px", 960) / B)
        karte = np.dstack([cv2.resize(c, (kb, kh), interpolation=cv2.INTER_AREA) for c in (t, hof, eng)])
        schreibe(np.round(np.clip(karte, 0, 1) * 255).astype(np.uint8), ziel / f"{datei}-tiefe.webp", verlustfrei=True)
        hb, hh = round(480 * BA / B), round(H * 480 / B)
        rgba = np.zeros((hh, hb, 4), np.uint8)
        # freistehend (buehne.frei): das Standbild bekommt die enge Figurmaske, sonst stünde ein dunkler Hof auf der Seite
        rgba[..., 3] = np.round(cv2.resize(alpha if K["buehne"].get("frei") else hof, (hb, hh), interpolation=cv2.INTER_AREA) * 255)
        schreibe(rgba, ziel / f"{datei}-hof.webp", 80, "RGBA")
        register[datei] = {"b": BA, "h": H, "breiten": breiten, "grund": K["grund"]}
        kopf = (z["kinn_y"] - z["scheitel_y"]) / H
        fg = alpha > 0.5
        spalten = fg.sum(axis=0).astype(np.float64)
        fest = K["exo"][name]["ausrichtung"]   # gemessen mit werkzeug/helm-suche.py, abgenommen am Deckungsbild
        ansichten[name] = {
            "foto": datei, "exo": f'{K["exo"][name]["bild"]}-{stand}',
            "ausrichtung": {"dx": fest["dx"], "dy": fest["dy"], "skala": fest["skala"], "drehung": 0.0, "fest": True},
            "anker": {"oben": round(z["scheitel_y"] / H, 4), "unten": 1.0,
                      "mx": round(float((spalten * np.arange(BA)).sum() / max(1.0, spalten.sum())) / BA, 4),
                      "x": round((z["kopf_x"] + PL) / BA, 4), "y": round(z["scheitel_y"] / H + 0.43 * kopf, 4),
                      "b": round(kopf / 1.45, 4), "kh": round(kopf, 4),
                      "auge": round(z["auge_y"] / H, 4), "schulter": round(z["schulter_y"] / H, 4)}}
        Image.fromarray(bild).save(arbeit / f"{name}-fertig.png")
        Image.fromarray(np.round(alpha * 255).astype(np.uint8)).save(arbeit / f"{name}-fertig-alpha.png")
        print(f"{datei}: {BA} x {H}, Figur {fg.mean() * 100:.1f} % der Fläche")
    for name, z in K["ziel"].items():
        if z.get("wie"):   # keine eigene Ansicht: zeigt dasselbe Bildpaar wie die genannte (der Kern erwartet drei Namen)
            ansichten[name] = json.loads(json.dumps(ansichten[z["wie"]]))

    # Helmbilder aus der Stufe `exo`
    with open(arbeit / "exo" / "register.json", encoding="utf-8") as f:
        E = json.load(f)
    for e in sorted({v["bild"] for n, v in K["exo"].items() if not K["ziel"][n].get("wie")}):
        for d in sorted((arbeit / "exo").glob(e + "-*.webp")):
            shutil.copyfile(d, ziel / d.name.replace(e, f"{e}-{stand}", 1))
        register[f"{e}-{stand}"] = E[e]
    aus = {"_hinweis": "Erzeugt von werkzeug/hero-fotos.py. Nicht von Hand ändern: Bühne und Plätze stehen in werkzeug/hero-fotos.json.",
           "buehne": K["buehne"], "satz": "a",
           "saetze": {"a": {"figuren": [{"id": "fietje", "alt": "", "ebene": 0, "platz": K["platz"], "ansichten": ansichten}]}},
           "bilder": register}
    with open(ziel / "figuren.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(aus, f, ensure_ascii=False, indent=1)
    for alt in vorhanden:
        if not any(alt.name.startswith(n + "-") for n in register):
            alt.unlink()
    print(f"{len(register)} Bilder, {sum(os.path.getsize(ziel / d) for d in os.listdir(ziel)) // 1024} KB in {ziel}")


def lage_matrix(a, bf, be):
    """Abbildung Exo-Pixel -> Foto-Pixel (beide Bildhöhe H): p = cf + d + s (q - ce), Einheit Bildhöhen."""
    s = a["skala"]
    return np.array([[s, 0, (bf / H / 2 + a["dx"] - s * be / H / 2) * H], [0, s, (0.5 + a["dy"] - s * 0.5) * H]], np.float32)


def deckung(K, arbeit):
    """Deckungsbild je Ansicht: Foto und Helm 50 % übereinander, Kontur Kopf (grün) und Helm (magenta),
    Augen und Kinnlinie (gelb), Visier-Ellipse (cyan), was vom Kopf aus dem Helm ragt (rot). Messwerte für die
    Abnahme: beide Augen im Visier, Anteil des Kopfs außerhalb des Helms, Abstand der Mütze (mit Bommel) zum Bildrand."""
    ziel = Path(K["ziel_ordner"])
    with open(ziel / "figuren.json", encoding="utf-8") as f:
        F = json.load(f)
    PL = K["rand_links_px"]
    fig = F["saetze"]["a"]["figuren"][0]
    for name, v in fig["ansichten"].items():
        z = K["ziel"][name]
        if z.get("wie"):
            continue
        bf, be = F["bilder"][v["foto"]], F["bilder"][v["exo"]]
        BF, BE = bf["b"], be["b"]
        foto = np.array(Image.open(ziel / f"{v['foto']}-{max(bf['breiten'])}.webp").convert("RGB"))
        exo_b = np.array(Image.open(ziel / f"{v['exo']}-{max(be['breiten'])}.webp").convert("RGB"))
        ft = np.array(Image.open(ziel / f"{v['foto']}-tiefe.webp").convert("RGB"))
        et = np.array(Image.open(ziel / f"{v['exo']}-tiefe.webp").convert("RGB"))
        a = v["ausrichtung"]; s = a["skala"]
        m = lage_matrix(a, BF, BE)
        exo_f = cv2.warpAffine(exo_b, m, (BF, H))
        helm = cv2.warpAffine(cv2.resize(et[..., 2], (BE, H)), m, (BF, H)) > 127
        kopf = cv2.resize(ft[..., 2], (BF, H)) > 127
        kx = z["kopf_x"] + PL
        kopf_oben = kopf.copy(); kopf_oben[int(z["kinn_y"]):] = False
        misch = np.round(foto * 0.5 + exo_f * 0.5).astype(np.uint8)
        for maske, farbe in ((kopf, (60, 230, 90)), (helm, (255, 60, 220))):
            kont, _ = cv2.findContours(maske.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            cv2.drawContours(misch, kont, -1, farbe, 2)
        vis = be["visier"]
        mess = {}
        vx, vy = m @ np.array([vis["x"] * BE, vis["y"] * H, 1.0])
        rx, ry = vis["rx"] * BE * s, vis["ry"] * H * s
        cv2.ellipse(misch, (int(vx), int(vy)), (int(rx), int(ry)), 0, 0, 360, (80, 220, 255), 2)
        for seite, ex in (("links", kx - z["augen_dx"][0]), ("rechts", kx + z["augen_dx"][1])):
            mess[f"auge_{seite}_im_visier"] = bool(((ex - vx) / rx) ** 2 + ((z["auge_y"] - vy) / ry) ** 2 <= 1)
            cv2.circle(misch, (int(ex), int(z["auge_y"])), 7, (255, 230, 60), 2)
        cv2.line(misch, (int(kx) - 220, int(z["kinn_y"])), (int(kx) + 220, int(z["kinn_y"])), (255, 230, 60), 2)
        heraus = kopf_oben & ~helm
        mess["kopf_ausserhalb_helm_prozent"] = round(100 * heraus.sum() / max(1, kopf_oben.sum()), 1)
        # Helmunterkante (ohne Fellkragen): unterste Zeile des Visiers plus Kinnpartie = Ende der Ellipse
        mess["kinn_y"] = int(z["kinn_y"]); mess["visier_unterkante_y"] = int(vy + ry)
        # Mütze samt Bommel: Abstand der Helmfigur zum linken und rechten Rand der Fotofläche (0 = angeschnitten)
        hx = np.nonzero(helm[: int(z["auge_y"])].any(axis=0))[0]
        mess["muetze_abstand_rand_px"] = [int(hx.min()), int(BF - 1 - hx.max())]
        mess["ausrichtung"] = {k2: a[k2] for k2 in ("dx", "dy", "skala")}
        rot = misch.copy(); rot[heraus] = (255, 40, 40)
        misch = np.round(misch * 0.6 + rot * 0.4).astype(np.uint8)
        x1 = min(BF, int(kx) + 560)
        teil = np.concatenate([foto[:, :x1], misch[:, :x1], exo_f[:, :x1]], axis=1)
        Image.fromarray(teil).resize((round(teil.shape[1] * 0.5), H // 2), Image.LANCZOS).save(arbeit / f"deckung-{name}.jpg", quality=88)
        print(name, json.dumps(mess, ensure_ascii=False))


if __name__ == "__main__":
    stufe, konf, arbeit = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    arbeit.mkdir(parents=True, exist_ok=True)
    with open(konf, encoding="utf-8") as f:
        K = json.load(f)
    {"basis": basis, "exo": exo, "fertig": fertig, "deckung": deckung}[stufe](K, arbeit)

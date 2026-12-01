"""Weihnachtsmütze für den NN-Referenzhelm mit Platz für Zipfel und Bommel (Fietjes Hero-Header).

Abgeleitet von bild-lokal/muetze.py (dort endet der Ausschnitt am linken Bildrand, der Bommel der Frontal- und
Rechtsansicht war abgeschnitten). Unterschied: Das Helmbild wird vor dem Ausschnitt links um --rand Pixel mit der
Grundfarbe erweitert, der Ausschnitt liegt mittig um den Kopf. Ergebnisse und _ausschnitt.json (links_px bezogen
auf das links erweiterte Bild) gehen in den Zielordner, nichts wird nach bild-lokal geschrieben.

    <bild-lokal>/.venv/Scripts/python.exe werkzeug/muetze-breit.py --ansicht frontal --anzahl 3 --ziel <ordner>

Nur die Maske wird neu gemalt (Raum über dem Helm + Helmkuppe für die Mütze, schmales Band am Halsansatz für Fell);
alles andere bleibt Original. Modell: SG161222/RealVisXL_V5.0 (SDXL, CreativeML Open RAIL++-M), lokal.
"""
import argparse
import os
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ORDNER = Path(os.environ.get("BILD_LOKAL", "C:/Users/frank/Projekte/bild-lokal"))   # Helmbilder (eingabe/) und Modell (hf/), nur gelesen
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("HF_HOME", str(ORDNER / "hf"))
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

# Frank 01.12.2026: Bommel fällt nach links, Mütze in der Perspektive des Helms, schlichter Fellkragen.
BLICK = {"frontal": "seen from the front", "links": "three-quarter view, head turned to the left",
         "rechts": "three-quarter view, head turned to the right"}
# Fietje (Frank 01.12.2026): Bommel rechts, nur für seine Fassung (--bommel rechts).
HUT = ("photorealistic red Santa Claus hat with white fur trim worn on a glossy white robot helmet, {blick}, "
       "the hat follows the helmet perspective, its long tip droops down on the {seite} side with a white pompom "
       "hanging at the {seite}, studio photo, dark navy background")
KRAGEN = ("close-up of real fluffy white faux fur with long soft hairs, Santa hat fur trim and simple fur collar on a white robot, {blick}, photorealistic, "
          "studio photo, dark navy background")
NEGATIV = "text, watermark, logo, cartoon, illustration, deformed, blurry, lowres, extra head"
# Fietje (Frank 01.12.2026): kein Fellkragen am Helm. Linksansicht Fanschal in den Farben von Union Berlin, Rechtsansicht
# in den Farben des FC Bayern, frontal nichts. Nur Vereinsfarben und Strickmuster: keine Wappen, keine Schrift.
RAND_FELL = ("close-up of real fluffy white faux fur with long soft hairs, Santa hat fur trim and white pompom, {blick}, photorealistic, "
             "studio photo, dark navy background")
SCHAL = {
    "union": ("photorealistic knitted football fan scarf wrapped around the neck of a glossy white robot, bold red and white block stripes, "
              "chunky wool knit, one end hanging down over the chest with white fringe tassels, {blick}, studio photo, dark navy background"),
    "bayern": ("photorealistic knitted football fan scarf wrapped around the neck of a glossy white robot, deep red wool with narrow white stripes "
               "and a thin blue and white trim line, chunky wool knit, one end hanging down over the chest with red fringe tassels, {blick}, "
               "studio photo, dark navy background"),
}
SCHAL_NEGATIV = NEGATIV + ", letters, words, crest, emblem, badge, fur"
SCHAL_FARBEN = {"union": [(196, 24, 30), (236, 236, 232)], "bayern": [(176, 14, 30), (176, 14, 30), (176, 14, 30), (236, 236, 232)]}
KOPFRAUM = 270          # Pixel Hintergrund, die über dem Bild ergänzt werden
B, H = 832, 1024        # Ausgabegröße (SDXL)


def vorbereiten(ansicht, bommel="links", rand=300, ziel=None, versatz=90, eingabe=None, schal=None):
    """schal: None = Fellkragen wie im Original; "kein" = weder Fell noch Schal; "union" / "bayern" = Fanschal."""
    src = Image.open(eingabe or ORDNER / "eingabe" / f"helm-{ansicht}.png").convert("RGB")
    a = np.asarray(src).astype(int)
    grund = a[5:40, -200:-5].reshape(-1, 3).mean(0)
    breit = Image.new("RGB", (src.width + rand, src.height), tuple(int(c) for c in grund))   # links Platz für den Bommel
    breit.paste(src, (rand, 0))
    src = breit
    a = np.asarray(src).astype(int)
    figur = np.abs(a - grund).sum(2) > 60
    ys, xs = np.where(figur[:, : int(src.width * 0.7)])
    oben = ys.min()
    zeile = np.where(figur[oben + 120, : int(src.width * 0.7)])[0]
    mitte = int((zeile.min() + zeile.max()) / 2)
    hoehe = src.height + KOPFRAUM
    breite = int(hoehe * B / H)
    links = max(0, mitte - breite // 2 - versatz)   # Ausschnitt nach links gerückt: Platz für Zipfel und Bommel
    ausschnitt = src.crop((links, 0, links + breite, src.height))
    # Halsansatz: schmalste Stelle der Figur zwischen Kinn und Schultern
    bereich = range(oben + 330, min(src.height - 60, oben + 720))
    breiten = [figur[y, mitte - 250:mitte + 250].sum() for y in bereich]
    hals_y = bereich[int(np.argmin(breiten))]
    leinwand = Image.new("RGB", (breite, hoehe), tuple(int(c) for c in grund))
    leinwand.paste(ausschnitt, (0, KOPFRAUM))
    # Kopfbreite in Leinwand-Koordinaten
    kx0, kx1 = zeile.min() - links, zeile.max() - links
    ky = oben + KOPFRAUM
    s = B / breite
    leinwand = leinwand.resize((B, H), Image.LANCZOS)
    # Ausschnitt festhalten: die passenden Personenfotos (gleiche Bildgeometrie 1600x900 wie der Helm)
    # werden genauso zugeschnitten, damit Foto und Agent pixelgenau übereinanderliegen.
    import json
    (ziel / "_ausschnitt.json").write_text(json.dumps({
        "quelle": f"referenzhelm-portraet-{ansicht}-1600.webp", "quellgroesse": [src.width, src.height], "rand_links_px": rand,
        "kopfraum_oben_px": KOPFRAUM, "links_px": links, "breite_px": breite, "hoehe_px": hoehe,
        "fuellfarbe": [int(c) for c in grund], "ausgabe": [B, H],
        "hinweis": "Quelle oben um kopfraum_oben_px mit fuellfarbe erweitern, dann (links_px, 0, links_px+breite_px, hoehe_px) ausschneiden, auf ausgabe skalieren",
    }, indent=2), encoding="utf-8")
    kx0, kx1, ky = int(kx0 * s), int(kx1 * s), int(ky * s)
    hy = int((hals_y + KOPFRAUM) * s)
    hx = int((mitte - links) * s)

    kb = kx1 - kx0
    # Form vorgeben (Frank: Bommel fällt nach links, Perspektive des Helms, schlichter Fellkragen):
    # grobe Farbskizze ins Bild malen, das Modell macht daraus mit mittlerer Stärke ein Foto.
    def p(fx, fy):
        if bommel == "rechts":      # Skizze an der Kopfmitte spiegeln
            # Zipfel etwas einziehen: rechts ist im Ausschnitt weniger Platz, sonst wird der Bommel abgeschnitten
            fx = 1 - (fx * 0.72 if fx < 0 else fx)
        return (kx0 + kb * fx, ky + kb * fy)

    rot, weiss = (172, 22, 28), (232, 232, 230)
    dy = 0.1   # Mütze sitzt auf der Kuppe, nicht darüber
    koerper = [p(0.98, 0.16 + dy), p(0.92, -0.22 + dy), p(0.62, -0.46 + dy), p(0.3, -0.44 + dy), p(0.02, -0.26 + dy),
               p(-0.2, -0.02 + dy), p(-0.3, 0.28 + dy), p(-0.19, 0.31 + dy), p(-0.06, 0.06 + dy), p(0.04, 0.16 + dy)]
    def box(a, b):
        (x0, y0), (x1, y1) = a, b
        return (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))

    rand = box(p(-0.03, 0.05 + dy), p(1.03, 0.28 + dy))
    r = 0.12
    bommel_ell = box(p(-0.27 - r, 0.36 + dy - r), p(-0.27 + r, 0.36 + dy + r))
    kr = (hx - kb * 0.5, hy - kb * 0.1, hx + kb * 0.5, hy + kb * 0.17)

    # Skizze: Rot glatt, Weiß mit Fellstruktur (Rauschen + Schatten), damit das Modell Fell statt Fläche malt
    weisslage = Image.new("L", (B, H), 0)
    wd = ImageDraw.Draw(weisslage)
    for e in (rand, bommel_ell) + ((kr,) if schal is None else ()):
        wd.ellipse(e, fill=255)
    rng = np.random.default_rng(7)
    fell = np.clip(rng.normal(225, 22, (H, B)), 150, 255).astype("uint8")
    fell = Image.fromarray(fell).filter(ImageFilter.GaussianBlur(1.2)).convert("RGB")
    skizze = leinwand.copy()
    ImageDraw.Draw(skizze).polygon(koerper, fill=rot)
    skizze = Image.composite(fell, skizze, weisslage.filter(ImageFilter.GaussianBlur(3)))

    def maske_aus(formen, wachsen, weich):
        m = Image.new("L", (B, H), 0)
        md = ImageDraw.Draw(m)
        for art, f in formen:
            (md.polygon if art == "poly" else md.ellipse)(f, fill=255)
        return m.filter(ImageFilter.MaxFilter(wachsen)).filter(ImageFilter.GaussianBlur(weich))

    hut = maske_aus([("poly", koerper), ("ell", rand), ("ell", bommel_ell)], 31, 10)
    fellmaske = maske_aus([("ell", rand), ("ell", bommel_ell)] + ([("ell", kr)] if schal is None else []), 25, 8)
    schalmaske = None
    if schal in SCHAL:
        # Skizze: Wickel um den Hals (Ellipse) und ein Ende, das über die Brust hängt; Blockstreifen quer zur Laufrichtung
        seite = -1 if bommel == "rechts" else 1          # das Ende hängt auf der Seite, zu der die Figur schaut
        wickel = (hx - kb * 0.60, hy - kb * 0.17, hx + kb * 0.60, hy + kb * 0.22)
        ex = hx + seite * kb * 0.22
        ende = [(ex - kb * 0.17, hy + kb * 0.04), (ex + kb * 0.17, hy + kb * 0.04), (ex + kb * 0.20, H - 6), (ex - kb * 0.20, H - 6)]
        form = Image.new("L", (B, H), 0)
        fd = ImageDraw.Draw(form)
        fd.ellipse(wickel, fill=255); fd.polygon(ende, fill=255)
        farben = SCHAL_FARBEN[schal]
        streifen = Image.new("RGB", (B, H))
        sd = ImageDraw.Draw(streifen)
        bw = max(18, int(kb * 0.13))
        for i, x0 in enumerate(range(0, B, bw)):          # am Hals stehen die Blöcke nebeneinander ...
            sd.rectangle((x0, 0, x0 + bw, int(hy + kb * 0.22)), fill=farben[i % len(farben)])
        for i, y0 in enumerate(range(int(hy + kb * 0.22), H, bw)):   # ... am hängenden Ende übereinander
            sd.rectangle((0, y0, B, y0 + bw), fill=farben[i % len(farben)])
        rng2 = np.random.default_rng(5)
        korn = np.clip(rng2.normal(1.0, 0.07, (H, B, 1)), 0.8, 1.2)
        streifen = Image.fromarray(np.clip(np.asarray(streifen) * korn, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.0))
        skizze = Image.composite(streifen, skizze, form.filter(ImageFilter.GaussianBlur(2)))
        schalmaske = form.filter(ImageFilter.MaxFilter(33)).filter(ImageFilter.GaussianBlur(9))
    return skizze, hut, fellmaske, schalmaske


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--ansicht", choices=["frontal", "links", "rechts"], required=True)
    a.add_argument("--anzahl", type=int, default=4)
    a.add_argument("--staerke", type=float, default=0.72)
    a.add_argument("--nur-maske", action="store_true")
    a.add_argument("--bommel", choices=["links", "rechts"], default="links")
    a.add_argument("--rand", type=int, default=300)
    a.add_argument("--versatz", type=int, default=90)
    a.add_argument("--ziel", required=True)
    a.add_argument("--seed", type=int)
    a.add_argument("--eingabe")                                  # eigenes Helmbild (z. B. vorgedreht mit helm-drehen.py)
    a.add_argument("--schal", choices=["kein", "union", "bayern"])  # ohne Angabe: Fellkragen wie im Original
    a.add_argument("--name")
    x = a.parse_args()

    ziel = Path(x.ziel) / (x.name or f"muetze-{x.ansicht}")
    ziel.mkdir(parents=True, exist_ok=True)
    bild, hut, kragen, schalmaske = vorbereiten(x.ansicht, x.bommel, x.rand, ziel, x.versatz, x.eingabe, x.schal)
    if schalmaske is not None:
        schalmaske.save(ziel / "_maske-schal.png")
    bild.save(ziel / "_eingabe.png")
    hut.save(ziel / "_maske-hut.png")
    kragen.save(ziel / "_maske-kragen.png")
    if x.nur_maske:
        return

    import torch
    from diffusers import StableDiffusionXLInpaintPipeline
    from huggingface_hub import snapshot_download

    pfad = snapshot_download("SG161222/RealVisXL_V5.0", allow_patterns=["*.json", "*.txt", "tokenizer*/*", "*fp16.safetensors"],
                             ignore_patterns=["RealVisXL_V5.0_fp16.safetensors"])
    pipe = StableDiffusionXLInpaintPipeline.from_pretrained(pfad, dtype=torch.float16, variant="fp16")
    pipe.enable_model_cpu_offload()
    blick = BLICK[x.ansicht]

    def male(basis, maske, prompt, seed, staerke, negativ=NEGATIV):
        g = torch.Generator("cpu").manual_seed(seed)
        out = pipe(prompt=prompt.format(blick=blick, seite=("right" if x.bommel == "rechts" else "left")), negative_prompt=negativ, image=basis, mask_image=maske,
                   width=B, height=H, strength=staerke, num_inference_steps=35, guidance_scale=6.0,
                   generator=g).images[0]
        m = np.asarray(maske).astype(float)[..., None] / 255.0
        neu = np.asarray(out.resize((B, H))).astype(float)
        alt = np.asarray(basis).astype(float)
        return Image.fromarray((neu * m + alt * (1 - m)).clip(0, 255).astype("uint8"))  # außerhalb exakt Original

    for i in range(x.anzahl):
        seed = x.seed + i if x.seed is not None else random.randrange(2**31)
        mit_hut = male(bild, hut, HUT, seed, x.staerke)          # Schritt 1: Mütze (Form aus der Skizze)
        fertig = male(mit_hut, kragen, KRAGEN if x.schal is None else RAND_FELL, seed + 1, 0.86)   # Schritt 2: Fell an Rand und Bommel (ohne --schal auch Kragen)
        if schalmaske is not None:                                # Schritt 3: Fanschal
            fertig = male(fertig, schalmaske, SCHAL[x.schal], seed + 2, 0.9, SCHAL_NEGATIV)
        fertig.save(ziel / f"bild-{seed}.png")
        print(f"{i + 1}/{x.anzahl} bild-{seed}.png", flush=True)


if __name__ == "__main__":
    main()

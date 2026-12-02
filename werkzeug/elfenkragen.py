"""Malt Fietje auf seinen Hero-Fotos einen gestrickten Rollkragen (lokales SDXL-Inpainting, Muster: bild-lokal/muetze.py).

    C:\\Users\\frank\\Projekte\\bild-lokal\\.venv\\Scripts\\python.exe werkzeug/elfenkragen.py \\
        werkzeug/hero-fotos.json <arbeitsordner> --ansicht links --variante schlicht --anzahl 3

Eingang: <arbeit>/<ansicht>-basis.png und <ansicht>-zone.png aus `hero-fotos.py basis`.
Gemalt wird NUR in der Kragenzone (unterhalb der Kinnlinie): Hals, Kleidung, Schultern. Gesicht, Haare und
alles oberhalb der Kinnlinie werden danach Pixel für Pixel aus dem Original zurückkopiert.
Ablauf je Bild: grobe Farbskizze (Form des Kragens) -> Inpainting mit hoher Stärke -> zweiter Durchgang mit
niedriger Stärke für die Maschenstruktur -> Schärfe und Körnung ans Foto angleichen.
Modell: SG161222/RealVisXL_V5.0 (SDXL, CreativeML Open RAIL++-M), liegt in bild-lokal/hf. Nichts geht ins Netz.
Ausgang: <arbeit>/kragen/<ansicht>-<variante>-<seed>.png (ganze Leinwand 1600 x 1170).
"""
import argparse
import json
import os
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BILD_LOKAL = Path(os.environ.get("BILD_LOKAL", "C:/Users/frank/Projekte/bild-lokal"))
os.environ.setdefault("HF_HOME", str(BILD_LOKAL / "hf"))
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
os.environ.setdefault("HF_HUB_OFFLINE", "1")

FENSTER = (0, 402, 1024, 1170)   # Ausschnitt der Leinwand, den das Modell sieht (1024 x 768)
VARIANTEN = {
    "schlicht": {
        "farbe": (158, 26, 30), "saum": None,
        "prompt": ("photo of a teenage boy wearing a plain red chunky knit turtleneck sweater, real wool, ribbed roll neck folded over, "
                   "visible knit stitches, natural fabric folds and shadows, {licht}, dark navy studio background, photorealistic, 85mm portrait photo"),
    },
    "elf": {
        "farbe": (30, 104, 52), "saum": (158, 26, 30),
        "prompt": ("photo of a teenage boy wearing a forest green chunky knit turtleneck sweater with a red knitted zigzag pointed elf collar lying on the shoulders, "
                   "small golden jingle bells on the collar points, real wool, visible knit stitches, natural fabric folds and shadows, {licht}, "
                   "dark navy studio background, photorealistic, 85mm portrait photo"),
    },
    # Fassung nach dem gewählten Bild der Linksansicht: dunkelgrüner Strick, rote Rippenblende am Hals, goldene Zackenkante
    "elfband": {
        "farbe": (24, 62, 44), "saum": "band",
        "prompt": ("photo of a teenage boy wearing a dark forest green knit sweater, the neckline is a wide red ribbed knit collar band "
                   "trimmed with a fine golden yellow zigzag edge, christmas elf sweater, real wool, visible knit stitches, natural fabric folds and shadows, "
                   "{licht}, dark navy studio background, photorealistic, 85mm portrait photo"),
    },
    # Wahl Frank 01.12.2026 (Bild mit grünem Pullover und rotem Kragen): derselbe Stil, aber der rote Rippenkragen ist ein
    # hoher Rollkragen, der den Hals bis knapp unter das Kinn umschließt; goldene Zackenkante am Fuß des Kragens.
    "elfrolli": {
        "farbe": (24, 62, 44), "saum": "rolli",
        "prompt": ("photo of a teenage boy wearing a dark forest green chunky knit sweater with a tall bright red ribbed turtleneck collar, "
                   "the red roll neck covers the whole neck and sits snugly right under the chin and jaw, the base of the red collar is trimmed "
                   "with a fine golden yellow zigzag edge, christmas elf sweater, real wool, visible knit stitches, soft shadow under the chin, "
                   "natural shoulders, natural fabric folds, {licht}, dark navy studio background, photorealistic, 85mm portrait photo"),
    },
}
FEIN = "macro photo of real chunky wool knitwear, ribbed turtleneck, individual knit stitches and yarn fibres, natural shadows, {licht}, photorealistic"
NEGATIV = ("cartoon, illustration, costume, plastic, felt, 3d render, text, watermark, logo, deformed, extra limbs, hands, necklace, "
           "skin, bare neck, bare shoulders, visible neck, gap between chin and collar, v-neck, crew neck, lowres, oversaturated")


def vorbereiten(K, arbeit, ansicht, variante):
    q = K["quellen"][ansicht]
    v = VARIANTEN[variante]
    basis = Image.open(arbeit / f"{ansicht}-basis.png").convert("RGB")
    zone = Image.open(arbeit / f"{ansicht}-zone.png").convert("L")
    grund = tuple(int(K["grund"].lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    skizze = basis.copy()
    d = ImageDraw.Draw(skizze)
    # in der Zone erst alles auf Grund (altes Hemd weg), dann die Kragenform; der Hals direkt unter dem Kinn bleibt als Anhalt stehen
    leer = Image.new("RGB", basis.size, grund)
    unten = zone.point(lambda p: 255 if p > 127 else 0)
    in_figur = bool(q.get("nur_in_figur"))
    if in_figur:
        # „In einem Stück“ (Frank 01.12.2026): nur die Kleidung des Fotos wird neu gestrickt. Kopf, Hals und der Umriss
        # der Figur bleiben das Foto; gemalt wird allein dort, wo im Foto schon Stoff ist (Zone ∩ Figur).
        figur = Image.open(arbeit / f"{ansicht}-alpha.png").convert("L").point(lambda p: 255 if p > 100 else 0)
        unten = Image.fromarray(np.minimum(np.asarray(unten), np.asarray(figur)))
        form = unten
    else:
        form = Image.new("L", basis.size, 0)
        ImageDraw.Draw(form).polygon([tuple(p) for p in q["skizze"]], fill=255)
        skizze = Image.composite(leer, skizze, Image.composite(unten, Image.new("L", basis.size, 0), unten))
    rng = np.random.default_rng(11)
    strick = np.clip(rng.normal(1.0, 0.10, (basis.height, basis.width, 1)), 0.7, 1.3) * np.array(v["farbe"])[None, None, :]
    # Rippen andeuten: senkrechte Streifen, damit das Modell Strick statt glatter Fläche malt
    rippen = 1 + 0.10 * np.sin(np.arange(basis.width) / 5.0)[None, :, None]
    strick = Image.fromarray(np.clip(strick * rippen, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.0))
    formzone = Image.fromarray(np.minimum(np.asarray(form), np.asarray(unten)))
    skizze = Image.composite(strick, skizze, formzone.filter(ImageFilter.GaussianBlur(2)))
    if v["saum"] == "band" and in_figur:   # rote Blende entlang der Kragenlinie des Fotos, nur auf dem Stoff
        lage = Image.new("RGB", basis.size)
        ld = ImageDraw.Draw(lage)
        linie = [tuple(p) for p in q["kinnlinie"]]
        ld.rectangle((0, 0) + basis.size, fill=v["farbe"])
        ld.polygon(linie + [(x, y + 58) for x, y in reversed(linie)], fill=(170, 28, 30))
        ld.line([(x, y + 58 + (9 if i % 2 else 0)) for i, (x, y) in enumerate(linie)], fill=(222, 180, 80), width=6)
        skizze = Image.composite(lage, skizze, formzone.filter(ImageFilter.GaussianBlur(1.5)))
    elif v["saum"] == "rolli":   # hoher roter Rippenkragen um den Hals (q["rolli"]), goldene Zackenlinie an seinem Fuß (q["rolli_fuss"])
        lage = Image.new("RGB", basis.size)
        rot = np.clip(np.array((176, 26, 30))[None, None, :] * (1 + 0.13 * np.sin(np.arange(basis.width) / 3.2))[None, :, None] * np.ones((basis.height, 1, 1)), 0, 255).astype("uint8")
        lage = Image.fromarray(rot)
        kragenform = Image.new("L", basis.size, 0)
        ImageDraw.Draw(kragenform).polygon([tuple(p) for p in q["rolli"]], fill=255)
        kragenform = Image.fromarray(np.minimum(np.asarray(kragenform), np.asarray(unten)))
        skizze = Image.composite(lage, skizze, kragenform.filter(ImageFilter.GaussianBlur(1.5)))
        fuss = [tuple(p) for p in q["rolli_fuss"]]
        zack = []
        for (x0, y0), (x1, y1) in zip(fuss, fuss[1:]):
            n = max(2, int(abs(x1 - x0) / 16))
            for i in range(n):
                t = i / n
                zack.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + (9 if i % 2 else 0)))
        ImageDraw.Draw(skizze).line(zack + [fuss[-1]], fill=(222, 180, 80), width=6)
    elif v["saum"] == "band":   # rote Blende um den Halsansatz, darunter eine goldene Zackenlinie
        d = ImageDraw.Draw(skizze)
        oben = [tuple(p) for p in q["skizze"] if p[1] < min(pp[1] for pp in q["skizze"]) + 110]
        oben.sort()
        band = oben + [(x, y + 62) for x, y in reversed(oben)]
        d.polygon(band, fill=(170, 28, 30))
        zack = []
        for i, (x, y) in enumerate(oben):
            zack.append((x, y + 62 + (10 if i % 2 else 0)))
        d.line(zack, fill=(222, 180, 80), width=6)
    elif v["saum"]:   # Zackenkragen andeuten: Dreiecke entlang der Schulterlinie
        d = ImageDraw.Draw(skizze)
        ys = [p[1] for p in q["skizze"]]
        y0 = min(ys) + 70
        xs = [p[0] for p in q["skizze"]]
        x0, x1 = max(40, min(xs) + 120), min(980, max(xs) - 160)
        n = 6
        for i in range(n):
            a = x0 + (x1 - x0) * i / n
            b = x0 + (x1 - x0) * (i + 1) / n
            d.polygon([(a, y0), (b, y0), ((a + b) / 2, y0 + 95)], fill=v["saum"])
            d.ellipse([(a + b) / 2 - 9, y0 + 92, (a + b) / 2 + 9, y0 + 110], fill=(214, 170, 60))
    # Maske: Zone, nach innen weich (nichts oberhalb der Kinnlinie ändert sich)
    maske = unten.filter(ImageFilter.MinFilter(5 if in_figur else 9)).filter(ImageFilter.GaussianBlur(3))
    maske = Image.fromarray(np.minimum(np.asarray(maske), np.asarray(unten)))
    return basis, skizze, maske


def main():
    a = argparse.ArgumentParser()
    a.add_argument("konfig")
    a.add_argument("arbeit")
    a.add_argument("--ansicht", required=True)
    a.add_argument("--variante", choices=list(VARIANTEN), default="schlicht")
    a.add_argument("--anzahl", type=int, default=3)
    a.add_argument("--seed", type=int)
    a.add_argument("--staerke", type=float, default=0.86)
    a.add_argument("--fein", type=float, default=0.32)
    a.add_argument("--nur-skizze", action="store_true")
    x = a.parse_args()
    arbeit = Path(x.arbeit)
    with open(x.konfig, encoding="utf-8") as f:
        K = json.load(f)
    q = K["quellen"][x.ansicht]
    basis, skizze, maske = vorbereiten(K, arbeit, x.ansicht, x.variante)
    ziel = arbeit / "kragen"
    ziel.mkdir(parents=True, exist_ok=True)
    skizze.crop(FENSTER).save(ziel / f"_{x.ansicht}-{x.variante}-skizze.png")
    maske.crop(FENSTER).save(ziel / f"_{x.ansicht}-maske.png")
    if x.nur_skizze:
        return

    import torch
    from diffusers import StableDiffusionXLInpaintPipeline
    from huggingface_hub import snapshot_download

    pfad = snapshot_download("SG161222/RealVisXL_V5.0", allow_patterns=["*.json", "*.txt", "tokenizer*/*", "*fp16.safetensors"],
                             ignore_patterns=["RealVisXL_V5.0_fp16.safetensors"])
    pipe = StableDiffusionXLInpaintPipeline.from_pretrained(pfad, dtype=torch.float16, variant="fp16")
    pipe.enable_model_cpu_offload()
    bw, bh = FENSTER[2] - FENSTER[0], FENSTER[3] - FENSTER[1]
    m_f = maske.crop(FENSTER)
    alt_f = basis.crop(FENSTER)
    m = np.asarray(m_f).astype(float)[..., None] / 255.0

    def male(bild, prompt, seed, staerke, schritte=36):
        g = torch.Generator("cpu").manual_seed(seed)
        out = pipe(prompt=prompt.format(licht=q.get("licht", "soft light")), negative_prompt=NEGATIV, image=bild, mask_image=m_f,
                   width=bw, height=bh, strength=staerke, num_inference_steps=schritte, guidance_scale=5.5, generator=g).images[0]
        neu = np.asarray(out.resize((bw, bh))).astype(float)
        return Image.fromarray((neu * m + np.asarray(alt_f).astype(float) * (1 - m)).clip(0, 255).astype("uint8"))

    for i in range(x.anzahl):
        seed = x.seed + i if x.seed is not None else random.randrange(2**31)
        roh = male(skizze.crop(FENSTER), VARIANTEN[x.variante]["prompt"], seed, x.staerke)
        fein = male(roh, FEIN, seed + 1, x.fein, 30)
        # Schärfe und Körnung ans Foto angleichen (nur in der Zone)
        f = np.asarray(fein).astype(float)
        if q.get("weich"):
            f = np.asarray(fein.filter(ImageFilter.GaussianBlur(q["weich"]))).astype(float)
        if q.get("korn"):
            f = f + np.random.default_rng(seed).normal(0, q["korn"], f.shape[:2] + (1,))
        f = (f * m + np.asarray(alt_f).astype(float) * (1 - m)).clip(0, 255).astype("uint8")
        ganz = basis.copy()
        ganz.paste(Image.fromarray(f), FENSTER[:2])
        name = f"{x.ansicht}-{x.variante}-{seed}.png"
        ganz.save(ziel / name)
        (ziel / (name[:-4] + ".txt")).write_text(json.dumps({"ansicht": x.ansicht, "variante": x.variante, "seed": seed, "staerke": x.staerke,
                                                            "fein": x.fein, "modell": "SG161222/RealVisXL_V5.0"}, indent=1), encoding="utf-8")
        print(f"{i + 1}/{x.anzahl} {name}", flush=True)


if __name__ == "__main__":
    main()

"""NICHT GENUTZT (Stand 01.12.2026): Die Gemini-API lehnte jeden Bildaufruf mit HTTP 402 ab
(Guthaben leer). Die Agentenbilder kommen aus der lokalen Erzeugung, siehe bueste-prompt.md.

Erzeugt das Bild des Weihnachts-KI-Agenten für die Scan-Büste – nur aus Text.

Es wird KEIN Foto an die API geschickt (Datenschutz). Der Schlüssel kommt aus der
Windows-Benutzervariable GEMINI_API_KEY und wird weder ausgegeben noch gespeichert.

Aufruf: python werkzeug/bueste-bild-erzeugen.py <variante> <zieldatei.png> [modell]
Varianten: muetze | schal
Prompt und Modell sind in werkzeug/bueste-prompt.md dokumentiert.
"""
import base64, json, os, sys, urllib.request, urllib.error

MODELL = "gemini-3-pro-image"

BASIS = (
    "Photorealistic studio portrait of a friendly humanoid AI robot bust, strictly frontal view, "
    "perfectly symmetrical, head centered horizontally, looking straight into the camera. "
    "Framing like a classic head-and-shoulders passport-style portrait in 3:4 portrait format: "
    "the top of the head sits at about 12 percent from the top edge, the chin at about 62 percent "
    "of the image height, shoulders cropped by the left, right and bottom edges. "
    "Smooth glossy white and brushed steel-grey armor shell, slender mechanical neck, "
    "the whole face is one large glossy black glass visor. Inside the visor glows a delicate "
    "lattice of ice crystals and six-armed snowflakes connected by thin frosty lines, in icy blue "
    "and cyan light. Subtle ice-blue glowing accent lines on helmet rim, neck and shoulders, "
    "a thin layer of frost on the shoulder plates. {zusatz} "
    "Very dark navy, almost black, plain background with a soft cold rim light and a few faint "
    "out-of-focus snow particles. Cinematic, high detail, 85mm lens, shallow depth of field. "
    "No text, no letters, no numbers, no logo, no watermark, no frame, no human face."
)

VARIANTEN = {
    "muetze": "The robot wears a small, tasteful red Santa hat with white fur trim and white "
              "pompom, sitting slightly tilted on top of the helmet; the hat is fully inside the frame.",
    "schal": "The robot wears a small red Santa hat with white fur trim and white pompom, slightly "
             "tilted on top of the helmet and fully inside the frame, and a cosy knitted scarf in "
             "red and dark green stripes wrapped loosely around the mechanical neck.",
}


def schluessel():
    s = os.environ.get("GEMINI_API_KEY")
    if not s and os.name == "nt":
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            s, _ = winreg.QueryValueEx(k, "GEMINI_API_KEY")
    if not s:
        sys.exit("GEMINI_API_KEY fehlt")
    return s.strip()


def main():
    variante, ziel = sys.argv[1], sys.argv[2]
    modell = sys.argv[3] if len(sys.argv) > 3 else MODELL
    prompt = BASIS.format(zusatz=VARIANTEN[variante])
    koerper = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["IMAGE"],
            "imageConfig": {"aspectRatio": "3:4", "imageSize": "1K"},
        },
    }
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{modell}:generateContent",
        data=json.dumps(koerper).encode("utf-8"),
        headers={"x-goog-api-key": schluessel(), "Content-Type": "application/json"},
    )
    try:
        antwort = json.load(urllib.request.urlopen(req, timeout=300))
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read()[:500].decode('utf-8', 'replace')}")
    print("Verbrauch:", json.dumps(antwort.get("usageMetadata", {})))
    for teil in antwort["candidates"][0]["content"]["parts"]:
        daten = teil.get("inlineData")
        if daten:
            with open(ziel, "wb") as f:
                f.write(base64.b64decode(daten["data"]))
            print("geschrieben:", ziel, daten.get("mimeType"))
            return
    sys.exit("kein Bild in der Antwort: " + json.dumps(antwort)[:500])


if __name__ == "__main__":
    main()

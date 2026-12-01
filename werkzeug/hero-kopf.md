# Hero-Header des Adventskalenders: Kern, Fotos, Elfenkragen, Helm

Stand 01.12.2026.

Über dem Kalender steht der **echte Bildpaar-Hero** der NeuralNautic-Seite, hier mit Fietje und dem
NN-Helm mit Weihnachtsmütze: volle Breite, erste Bildschirmhöhe, Mausspur legt den Helm frei, die
Figur schaut der Maus nach (links, frontal, rechts, Wechsel als Scan-Band), Leerlauf-Scan,
Scrollen wandelt das Porträt zum Helm (gepinnte Strecke), danach folgt der Kalender. Die frühere
kleine Scan-Büste unten rechts ist entfernt.

**Freistehend:** Der Header hat keine eigene Bühnenfläche und keinen Rahmen. Mit `buehne.frei`
ist das WebGL-Canvas durchsichtig, der Grund-Shader zeichnet nichts, die Figur bekommt ihre
Deckkraft aus der Figurmaske (Kanal B der `-tiefe`-Karte). Fietje steht als Elf auf dem
Seitenhintergrund; Mütze und Bommel dürfen über jeden Rand der Figur hinaus. Das Netz im
Hintergrund entfällt damit, die Eiskristalle laufen nur im Visier. Beschreibung des Kerns: `funnel-vorlage/docs/HERO.md`.

## Was wo liegt

| Datei | Inhalt | Herkunft |
|---|---|---|
| `kern/hero/`, `kern/netz/`, `kern/three/` | Hero-Kern, Netz mit Eiskristallen, three 0.174.0 (MIT, `kern/three/LICENSE`) | unverändert aus `for42-waihnachtskalender/public/kern`, Stand `94425cb` (dort `werkzeug/kern-holen.py`; vier Anpassungen am Kern, im Code mit `WK:` markiert: three als lokale Datei, Eiskristall-Knoten zweimal, `frei` für die freistehende Figur), Stand in `kern/HERKUNFT.txt` |
| `hero-kopf.js` | Einfassung: Header nur, solange der Kalender offen ist; Knopf „Zum Kalender“ | eigen |
| `style.css`, Abschnitt „Hero-Header“ | Lage, Text, Knopf | eigen |
| `images/hero/` | Fotos, Helmbilder, Karten (`-hof`, `-tiefe`, `-visier`), `figuren.json` | `werkzeug/hero-fotos.py` |
| `_headers` | `/images/hero/*` mit `Cache-Control: no-cache` | Bilder und Werte gehören zusammen |

Es gibt keine CSP auf dieser Seite. Der Kern käme mit `script-src 'self'` aus (three liegt lokal,
keine Import-Map, kein Worker, kein `eval`).

## Fotos: was echt ist und was nicht

| Ansicht | Herkunft |
|---|---|
| links | **echtes Foto**, `IMG_5997.jpg` (dasselbe Bild wie `images/advent/tuer-09.jpg`), freigestellt |
| rechts | dasselbe echte Foto, **gespiegelt** |
| frontal | **abgeleitet**, kein eigenes Foto: `werkzeug/frontal-ableiten.py` dreht den Kopf des Linksfotos über die Tiefenkarte um 22 Grad zur Kamera. Reine Geometrie, kein Bildmodell: Es bleiben die echten Bildpunkte des Fotos, nur verschoben; die abgewandte Wange wird gedehnt, Lücken (0,04 % der Fläche) aus der Umgebung gefüllt |
| Kragen, Schultern (alle Ansichten) | **KI-erzeugt**, lokal (SDXL-Inpainting), nur unterhalb der Kinnlinie; Gesicht, Haare und Ohren sind Pixel für Pixel das Foto |
| Helm mit Mütze | KI-erzeugt (Referenzhelm der for42-/NN-Seiten, Mütze lokal gemalt) |

Ein echtes Frontalfoto in brauchbarer Größe gibt es nur von 2023 (`IMG_5044.HEIC`, dunkel,
unscharf, Blick nach unten). Es steht als `ersatz_frontal_echt` in `hero-fotos.json` und wird
nicht verwendet. Ein neues Frontalfoto lässt sich als `quellen.frontal` eintragen.

Kein Foto verlässt den Rechner. EXIF steckt in keiner Ausgabe (die Bilder entstehen aus
Pixelfeldern, WebP ohne Metadaten).

## Ablauf (Arbeitsordner außerhalb des Repos, z. B. im Scratchpad)

```bash
python -I werkzeug/hero-fotos.py basis werkzeug/hero-fotos.json <arbeit>          # freistellen, in die Bildgeometrie setzen
python -I werkzeug/frontal-ableiten.py werkzeug/hero-fotos.json <arbeit>          # Frontansicht aus dem Linksfoto
<bild-lokal>/.venv/Scripts/python.exe werkzeug/elfenkragen.py werkzeug/hero-fotos.json <arbeit> --ansicht links --variante elf --anzahl 3
<bild-lokal>/.venv/Scripts/python.exe werkzeug/elfenkragen.py werkzeug/hero-fotos.json <arbeit> --ansicht frontal --variante elfband --anzahl 4
#   gewähltes Bild je Ansicht nach <arbeit>/<ansicht>-kragen.png kopieren (Wahl steht in hero-fotos.json, "kragen")
<bild-lokal>/.venv/Scripts/python.exe werkzeug/muetze-breit.py --ansicht frontal --anzahl 3 --ziel <arbeit>/muetze
python -I werkzeug/hero-fotos.py exo werkzeug/hero-fotos.json <arbeit>            # Helmbilder mit Mütze, links erweitert
python -I werkzeug/hero-fotos.py fertig werkzeug/hero-fotos.json <arbeit>         # schreibt images/hero/
python -I werkzeug/helm-suche.py werkzeug/hero-fotos.json                         # Helm-Lage je Ansicht messen
python -I werkzeug/hero-fotos.py deckung werkzeug/hero-fotos.json <arbeit>        # Deckungsbilder und Messwerte
python werkzeug/hero-abnahme.py http://127.0.0.1:8000/ <ordner> <übersicht.html>  # Abnahme an der laufenden Seite
```

Vor jedem GPU-Lauf `nvidia-smi` ansehen: nur ein Lauf zugleich (8 GB).

## Bildgeometrie

- Arbeitsbild 1600 × 1170 (wie die Vorlagen-Porträts: 900 hoch plus 270 Kopfraum für die Mütze),
  Scheitel bei y = 327, Kinn bei 915 bis 921, Kopfmitte bei x = 365 bis 411.
- Ausgabe **1900 × 1170**: alle Bilder sind links um `rand_links_px` = 300 erweitert (Foto mit
  Grundfarbe, Karten mit Null). Grund: Der Kern zeichnet den Helm nur innerhalb der Fläche des
  Fotos; Zipfel und Bommel der Mütze ragen links über den alten Bildrand hinaus und wurden
  abgeschnitten. Breiten 1900, 1188, 760.
- Der Hintergrund der Fotos ist einfarbig (`#061419`); gezeichnet wird er nicht, weil die Figur
  freisteht. Die `-hof`-Maske (Standbild ohne WebGL) ist deshalb die enge Figurmaske.
- Handy: `platz.mobil.kopf` = 0,185. Größer passt die Mütze samt Bommel nicht in 390 px Breite
  (der Bommel hängt je nach Ansicht links oder rechts).

## Elfenkragen

`werkzeug/elfenkragen.py`, Muster `bild-lokal/muetze.py`: grobe Farbskizze in der Kragenzone,
Inpainting mit Stärke 0,86, zweiter Durchgang mit 0,32 für die Maschen, danach Körnung ans Foto
angeglichen. Die Zone beginnt an der von Hand gesetzten Kinnlinie (`quellen.<ansicht>.kinnlinie`)
und reicht bis zum unteren Rand; darüber wird nichts verändert.

Gewählt: dunkelgrüner Strick mit roter Rippenblende am Hals und goldener Zackenkante
(links: Variante `elf`, Seed 4101; frontal: Variante `elfband`, Seed 6102; rechts ist die
gespiegelte Linksansicht). Erzeugt wurden je Ansicht mehrere Varianten, auch schlichte rote
Rollkragen; die Bögen liegen im Arbeitsordner.

## Helm auf dem Kopf: messen statt schätzen

Für jede Ansicht gilt als Abnahme: beide Augen hinter dem Visier, Kinn an der Helmunterkante,
Helmumriss umschließt den Kopf, nichts steht seitlich heraus, Mütze samt Bommel ganz im Bild.

- `werkzeug/helm-suche.py` sucht Größe und Lage des Helms, bei der kein Teil des Kopfs (Scheitel
  bis knapp über dem Kinn) aus der Helmfigur ragt und beide Augen gleich weit von der Visiermitte
  liegen; ausgegeben wird `exo.<ansicht>.ausrichtung` für `hero-fotos.json`.
- `hero-fotos.py deckung` schreibt je Ansicht Foto, Mischbild 50 % mit Konturen und Helm
  nebeneinander und die Messwerte.
- `werkzeug/hero-abnahme.py` prüft dasselbe an der laufenden Seite (1440, 1920, 390) und schreibt
  eine Übersicht.

## Modelle (alle lokal)

| Modell | Zweck | Quelle | Lizenz |
|---|---|---|---|
| BiRefNet-portrait (ONNX, 973 MB) | Freistellen | `huggingface.co/onnx-community/BiRefNet-portrait-ONNX`, SHA-256 `1ba1c8ff…668f99` | MIT |
| Depth Anything V2 Small (ONNX, 99 MB) | Tiefenkarte, Drehung zur Frontansicht | `huggingface.co/onnx-community/depth-anything-v2-small` (lag schon vor) | Apache-2.0 |
| RealVisXL V5.0 (SDXL, in `bild-lokal/hf`) | Kragen, Mütze | `huggingface.co/SG161222/RealVisXL_V5.0` (lag schon vor) | CreativeML Open RAIL++-M |

Die ONNX-Modelle liegen in `~/.cache/funnel-modelle/`, nicht im Repo.

## Tests

`python test_hero_kopf_browser.py` (Server auf Port 8000 oder `FIETJE_TEST_URL`): Mausspur, Blick
links/frontal/rechts, Leerlauf-Scan, Umwandlung beim Scrollen, Kalender darunter klickbar, 390 px,
Standbild ohne WebGL und bei reduzierter Bewegung. `test_advent_browser_ablauf.py` prüft den
Header im Ablauf des Kalenders mit.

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

## Fotos: ein Stück je Ansicht

Vorgabe Frank, 01.12.2026: je Ansicht ein durchgehendes Foto, kein Zusammensetzen von Kopf und
Körper; danach der Helm im Winkel dieses Fotos.

| Ansicht | Herkunft |
|---|---|
| links | **echtes Foto**, `IMG_5997.jpg` (dasselbe Bild wie `images/advent/tuer-09.jpg`), freigestellt. Kopf und Haare sind Pixel für Pixel das Foto |
| rechts | dasselbe echte Foto, **gespiegelt** |
| frontal | **keine eigene Ansicht.** `ziel.frontal` zeigt in `figuren.json` mit `"wie": "links"` auf das Bildpaar der Linksansicht; `hero-kopf.js` nimmt es heraus, gezeigt werden nur links und rechts |
| Hals, Kragen, Schultern | **KI-erzeugt, lokal:** dunkelgrüner Strickpullover mit hohem rotem Rippen-Rollkragen, gemalt ab knapp unter dem Kinn |
| Helm mit Mütze | KI-erzeugt (Referenzhelm der for42-/NN-Seiten, Mütze lokal gemalt) |

Verworfen (Frank, 01.12.2026): die aus dem Linksfoto abgeleitete Frontansicht
(`werkzeug/frontal-ableiten.py`, Kopf über die Tiefenkarte zur Kamera gedreht) und ein Kragen,
der direkt unter dem Kinn ansetzt. Der Kopf wirkte aufgesetzt. Das Werkzeug liegt noch da, die
Werte stehen unter `nicht_verwendet` in `hero-fotos.json`. Ein echtes Frontalfoto in brauchbarer
Größe gibt es nur von 2023 (`IMG_5044.HEIC`, dunkel, unscharf, Blick nach unten;
`ersatz_frontal_echt`). Ein neues Frontalfoto lässt sich als `quellen.frontal` eintragen.

Kein Foto verlässt den Rechner. EXIF steckt in keiner Ausgabe (die Bilder entstehen aus
Pixelfeldern, WebP ohne Metadaten).

**Freistellung:** BiRefNet-portrait liefert eine weiche Maske; sie steht unverändert im Kanal B
der `-tiefe`-Karte (960 px breit je 1600), der Kern reicht sie weich durch (Anpassung
`WK (Fietje)` in `kern/hero/shader.js`, im for42-Kalender ist die Kante härter). An der
Bildunterkante läuft die Figur über 110 px aus.

**Dateinamen mit Stand:** `fietje-links-<MMTTHHMM>-1900.webp`. Bilder und `figuren.json`
gehören zusammen; mit jedem Lauf von `fertig` wechseln die Namen, ein Browser kann also keine
alten Bilder mit neuen Werten mischen.

## Ablauf (Arbeitsordner außerhalb des Repos, z. B. im Scratchpad)

```bash
python -I werkzeug/hero-fotos.py basis werkzeug/hero-fotos.json <arbeit>          # freistellen, in die Bildgeometrie setzen
<bild-lokal>/.venv/Scripts/python.exe werkzeug/elfenkragen.py werkzeug/hero-fotos.json <arbeit> --ansicht links --variante elfrolli --anzahl 4
#   gewähltes Bild je Ansicht nach <arbeit>/<ansicht>-kragen.png kopieren (Wahl steht in hero-fotos.json, "kragen")
#   Helm drehen, Mütze und Schal: siehe Abschnitt „Helme im Winkel des Fotos“
python -I werkzeug/hero-fotos.py exo werkzeug/hero-fotos.json <arbeit>            # Helmbilder mit Mütze, links erweitert
python -I werkzeug/hero-fotos.py fertig werkzeug/hero-fotos.json <arbeit>         # schreibt images/hero/
python -I werkzeug/helm-suche.py werkzeug/hero-fotos.json                         # Helm-Lage je Ansicht messen
python -I werkzeug/hero-fotos.py deckung werkzeug/hero-fotos.json <arbeit>        # Deckungsbilder und Messwerte
python werkzeug/hero-abnahme.py http://127.0.0.1:8000/ <ordner> <übersicht.html>  # Abnahme an der laufenden Seite
```

Vor jedem GPU-Lauf `nvidia-smi` ansehen: nur ein Lauf zugleich (8 GB).

## Bildgeometrie

- Arbeitsbild 1600 × 1170 (wie die Vorlagen-Porträts: 900 hoch plus 270 Kopfraum für die Mütze),
  Scheitel bei y = 327, Kinn bei 921, Kopfmitte bei x = 404 bis 411.
- Ausgabe **1900 × 1170**: alle Bilder sind links um `rand_links_px` = 300 erweitert (Foto mit
  Grundfarbe, Karten mit Null). Grund: Der Kern zeichnet den Helm nur innerhalb der Fläche des
  Fotos; Zipfel und Bommel der Mütze ragen links über den alten Bildrand hinaus und wurden
  abgeschnitten. Breiten 1900, 1188, 760.
- Der Hintergrund der Fotos ist einfarbig (`#061419`); gezeichnet wird er nicht, weil die Figur
  freisteht. Die `-hof`-Maske (Standbild ohne WebGL) ist deshalb die enge Figurmaske.
- Handy: `platz.mobil.kopf` = 0,185. Größer passt die Mütze samt Bommel nicht in 390 px Breite
  (der Bommel hängt je nach Ansicht links oder rechts).

## Pullover: grün mit hohem rotem Rippen-Rollkragen

`werkzeug/elfenkragen.py`, Muster `bild-lokal/muetze.py`: Farbskizze, Inpainting mit Stärke 0,86,
zweiter Durchgang mit 0,32 für die Maschen, danach Körnung ans Foto angeglichen.

Eingebaut (Wahl Frank, 02.12.2026): dunkelgrüner Strickpullover mit hohem rotem Rippen-Rollkragen
und goldener Kante am Kragenfuß, Variante `elfrolli`, Seed 9701 aus vier Varianten (9700 bis
9703). Die Zone beginnt knapp unter dem Kinn (`kinnlinie`), der Kragen umschließt den Hals, die
Schultern sind mitgemalt (`nur_in_figur` aus). Kopf und Haare bleiben das Foto; Hals, Kragen und
Schultern sind erzeugt.

Abgelöst: ganz roter Rollkragen nur innerhalb des Umrisses (Seed 9501; der Hals wirkte in der
gespiegelten Ansicht hart abgeschnitten, weil der Umriss des Fotos dort keine Schultern hat) und
grüner Elfenstrick nur auf dem Trikot (Seed 9101).

## Blick: links und rechts gleich oft

Es gibt zwei Ansichten. `hero-kopf.js` nimmt `frontal` aus den Figuren heraus und führt die
Ansicht selbst (`blick`, über `setAnsicht` des Kerns; jeder Wechsel läuft als Scan-Band):

- Maus: linke Fensterhälfte links, rechte Fensterhälfte rechts, Hysterese ±6 % um die Mitte.
- Ohne Mausbewegung (4 s) und auf dem Handy: alle 4,5 s zufällig links oder rechts, nie mehr
  als zweimal dieselbe in Folge. Auch die Startansicht ist zufällig.

## Helme im Winkel des Fotos, Mütze, Schal

Der Referenzhelm schaut stärker zur Seite als Fietje auf dem Foto. `werkzeug/helm-drehen.py`
dreht ihn deshalb über seine Tiefenkarte um 20 Grad zur Kamera (reine Geometrie wie bei
`frontal-ableiten.py`; derselbe Helm, die Aufschrift auf der Wange bleibt; Tiefen- und
Visierkarte werden mitgedreht, Lücken 0,07 bis 0,13 % der Fläche aus der Umgebung gefüllt).
Das ist der von Frank freigegebene Rückfallweg; ControlNet Depth ist nicht verwendet.

Darauf malt `werkzeug/muetze-breit.py` (SDXL-Inpainting, lokal) die Mütze mit Bommel nach hinten
und statt des Fellkragens einen gestrickten Fanschal: Linksansicht in den Farben von Union
Berlin (rot-weiße Blockstreifen), Rechtsansicht in den Farben des FC Bayern (rot mit weißen
Streifen). Nur Vereinsfarben und Strick, keine Wappen, keine Schrift.

```bash
python -I werkzeug/helm-drehen.py <bild-lokal>/eingabe/helm-links.png <funnel>/public/bilder/referenzhelm-portraet-links-tiefe.webp <arbeit>/helm/links-20.png --winkel 20 --achse 400 --visier <funnel>/public/bilder/referenzhelm-portraet-links-visier.webp
<bild-lokal>/.venv/Scripts/python.exe werkzeug/muetze-breit.py --ansicht links --bommel rechts --schal union --eingabe <arbeit>/helm/links-20.png --name links --anzahl 2 --ziel <arbeit>/helm-neu
```

Rechts entsprechend mit `--winkel -20`, `--bommel links`, `--schal bayern`. Eingebaut: links
Seed 8100, rechts Seed 8200 (je zwei Varianten erzeugt, Bogen `helme-neu.jpg`). Für eine
Frontansicht liegen zwei Mützen ohne Fell und ohne Schal bereit (Seeds 8300, 8301), sie werden
nicht gezeigt, solange es kein Frontalfoto gibt.

## Netz mit Eiskristallen: ganze Seite und Kalender

Solange der Kalender offen ist, liegt hinter dem ganzen Seiteninhalt das neuronale Netz mit
Eisblumen nach der Vorlage des for42-Kalenders (`schnee-netz.js`): sechsarmige Eiskristalle als
Knoten, langsam fallend, Frostfäden, gelegentlich ein Signal. Code: `erzeugeNetz()` in
`advent.js`, zwei Flächen:

- `#netz-hintergrund`: am Fenster fixiert, `z-index: -1` (über dem Seitengrund, hinter allem
  anderen), bis 90 Knoten, Kristalle 0,64, Fäden bis 0,5 (fällt mit der Länge). Im Header läuft
  es hinter der freigestellten Figur durch.
- `#advent-schnee`: im Kalenderrahmen, der einen eigenen deckenden Grund hat; etwas zarter
  (0,5 / 0,36, bis 70 Knoten), damit die Türchen lesbar bleiben.

Eisblau und Weiß. Aus auf anderen Seiten (`body.hat-netz` fehlt), Pause bei verborgenem Tab, bei
reduzierter Bewegung gar nicht. Das frühere Start-Konfetti entfällt im Advent (`app.js`).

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

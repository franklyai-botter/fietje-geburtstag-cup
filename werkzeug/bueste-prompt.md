# Scan-Büste im Adventskalender: Bilder und Herkunft

Stand 01.12.2026.

Unten rechts steht, solange der Adventskalender offen ist, eine freistehende Figur ohne Rahmen:
Fietjes Foto, darüber in Kopfgröße der Helm des Weihnachts-KI-Agenten in der Linksansicht.

- **Scan:** Eine leuchtende Kante verwandelt das Foto in den Agenten und zurück. Die Figur ist
  am Fenster fixiert; jedes Scrollen schiebt die Kante weiter, im Leerlauf läuft alle ~5 s ein
  Durchlauf von selbst.
- **Mausspur:** Wo der Zeiger über der Figur ist, legt eine weiche, nachziehende Spur den Helm
  frei und verblasst nach etwa einer Sekunde. Auf dem Handy zeichnet Wischen über der Figur.
- Sie fängt nie Klicks ab und verdeckt nichts (rückt sonst nach rechts aus dem Fenster).

Skript `scan-bueste.js` (dasselbe wie im for42-Kalender vor dessen Umstieg auf den Hero-Kern),
Konfiguration `bueste-konfig.js`, Stile im Abschnitt „Scan-Büste“ der `style.css`.

| Datei | Inhalt | Herkunft |
|---|---|---|
| `images/bueste/fietje-links.webp` | Porträt, 600 x 720 px, WebP mit Alpha, ohne EXIF | aus `images/advent/tuer-09.jpg`: erst `werkzeug/bueste-zuschnitt.py` (+ `bueste-zuschnitt.json`), dann `werkzeug/bueste-vignette.py` |
| `images/bueste/agent-links.webp` | NN-Helm in der Linksansicht mit Mütze und Fell, freigestellt, 600 x 581 px | dieselbe Datei wie `public/bueste/agent-links.webp` im for42-Kalender (Stand `a4b9848`) |
| `images/bueste/agent-links-visier.webp` | Maske des Visierglases, deckungsgleich zum Agentenbild | ebenso aus dem for42-Kalender |
| `bueste-konfig.js` | Person, Ansicht (`links`), Agentenbild, Visiermaske, Lage des Helms, Schutzliste | von Hand |

## Foto: weiche Vignette statt Freistellung

Für Fietjes Foto gibt es keine Freistellmaske. Es läuft als weiche Vignette in den
Seitenhintergrund aus (`werkzeug/bueste-vignette.py`: Ellipse um den Kopf, innen deckend, zum
Rand durchsichtig, unten weich auslaufend). Dafür braucht es kein Modell und keinen Download.
Der Ausschnitt lässt über dem Kopf Platz für die Mütze.

```bash
python werkzeug/bueste-zuschnitt.py werkzeug/bueste-zuschnitt.json
python werkzeug/bueste-vignette.py images/bueste/fietje-links.webp
```

## Helm: auf Fietjes Kopf eingepasst

Das Agentenbild hat die Geometrie der for42-Bilder, nicht die von Fietjes Foto. Es wird
deshalb nicht umgerechnet, sondern zur Laufzeit eingepasst: `lage: { x, y, b }` in
`bueste-konfig.js` gibt linke obere Ecke und Breite in Prozent des Felds (600 x 720) an. Mit
`{ x: -8, y: 5.3, b: 128 }` umschließt der Helm Fietjes Kopf (Scheitel und Kinn liegen im
Helm, das Gesicht hinter dem Visier). Die Visiermaske liegt immer deckungsgleich auf dem
Agentenbild und wandert mit.

**Neue Mützen-Fassung:** `agent-links.webp` und `agent-links-visier.webp` aus dem for42-Kalender
unter denselben Namen ersetzen. Sitzt der Helm danach anders, nur die drei Zahlen in `lage`
ändern.

## Datenschutz

Fietjes Foto bleibt lokal. Es geht an **keinen** externen Dienst, auch nicht als Vorlage für
ein Agentenbild.

## Nicht genutzt: Gemini-API (Guthaben leer)

`werkzeug/bueste-bild-erzeugen.py` sollte ein Agentenbild nur aus Text über die Gemini-API
erzeugen (Modell `gemini-3-pro-image`). Am 01.12.2026 hat die API jeden Aufruf mit HTTP 402
abgelehnt (Guthaben der Vorauszahlung leer), Kosten 0 USD. Das Skript bleibt als Beleg, wird
aber nicht gebraucht.

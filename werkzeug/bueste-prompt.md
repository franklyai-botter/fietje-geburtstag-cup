# Scan-Büste im Adventskalender: Bilder und Herkunft

Stand 01.12.2026.

Unten rechts steht, solange der Adventskalender offen ist, eine freistehende Figur ohne Rahmen:
Fietjes Foto wird von einer leuchtenden Scankante in einen Weihnachts-KI-Agenten verwandelt und
zurück. Die Figur ist am Fenster fixiert, der Scan hängt am Scrollen der Seite. Skript
`scan-bueste.js`, Konfiguration `bueste-konfig.js`, Stile im Abschnitt „Scan-Büste“ der
`style.css`.

| Datei | Inhalt | Herkunft |
|---|---|---|
| `images/bueste/fietje-links.webp` | Porträt, 600 x 720 px, WebP mit Alpha, ohne EXIF | aus `images/advent/tuer-09.jpg`: erst `werkzeug/bueste-zuschnitt.py` (+ `bueste-zuschnitt.json`), dann `werkzeug/bueste-vignette.py` |
| `images/bueste/agent-links.webp` | Weihnachts-KI-Agent, 600 x 720 px, WebP mit Alpha | **Übergangsbild** mit derselben Vignette, siehe unten |
| `bueste-konfig.js` | Person, Ansicht (`links`), Agentenbild mit Visier- und Ausschnittwerten | von Hand |

## Kein Rahmen, weiche Vignette

Für Fietjes Foto gibt es keine Freistellmaske. Statt eines harten Ausschnitts läuft das Bild
als weiche Vignette in den Seitenhintergrund aus (`werkzeug/bueste-vignette.py`: Ellipse um den
Kopf, innen deckend, zum Rand durchsichtig, unten weich auslaufend). Dafür braucht es kein
Modell und keinen Download.

```bash
python werkzeug/bueste-zuschnitt.py werkzeug/bueste-zuschnitt.json
python werkzeug/bueste-vignette.py images/bueste/fietje-links.webp
```

## Datenschutz

Fietjes Foto bleibt lokal. Es geht an **keinen** externen Dienst, auch nicht als Vorlage für
ein Agentenbild.

## Agentenbild: vorerst das Übergangsbild

`images/bueste/agent-links.webp` ist weiter das Übergangsbild vom 01.12.2026: der frontale
Referenzhelm der NeuralNautic-Seite (eigenes KI-generiertes Bild) mit einer lokal gezeichneten
Mütze, jetzt mit derselben Vignette wie das Foto, damit kein Kasten zu sehen ist. Ein eigenes
Agentenbild für Fietje wird nachgeliefert:

1. Bild als 600 x 720 px WebP mit Alpha unter `images/bueste/agent-links.webp` ablegen
   (oder ohne Alpha ablegen und `python werkzeug/bueste-vignette.py images/bueste/agent-links.webp`).
2. `visier` in `bueste-konfig.js` anpassen: `[cx, cy, rx, ry]` als Anteil von Breite und Höhe
   (weiche Ellipse) oder der Dateiname einer Visiermaske. Dorthin zeichnet das Skript die
   Eiskristalle. Feinlage über `ausschnitt`.

## Nicht genutzt: Gemini-API (Guthaben leer)

`werkzeug/bueste-bild-erzeugen.py` sollte ein Agentenbild nur aus Text über die Gemini-API
erzeugen (Modell `gemini-3-pro-image`). Am 01.12.2026 hat die API jeden Aufruf mit HTTP 402
abgelehnt (Guthaben der Vorauszahlung leer), Kosten 0 USD. Das Skript bleibt als Beleg, wird
aber nicht gebraucht.

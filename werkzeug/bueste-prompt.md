# Scan-Büste im Adventskalender: Bilder, Prompt, Modell

Stand 01.12.2026.

In der rechten unteren Ecke des Kalenders steht statt des Weihnachtsmanns eine Büste: Fietjes
Foto wird von einer leuchtenden Scankante in einen Weihnachts-KI-Agenten verwandelt und wieder
zurück. Skript `scan-bueste.js`, Stile im Abschnitt „Scan-Büste“ der `style.css`.

| Datei | Inhalt | Herkunft |
|---|---|---|
| `images/bueste/fietje-links.webp` | Porträt, 600 x 720 px, ohne EXIF | aus `images/advent/tuer-09.jpg`, `werkzeug/bueste-zuschnitt.py` + `bueste-zuschnitt.json` |
| `images/bueste/agent-links.webp` | Weihnachts-KI-Agent, 600 x 720 px | **Übergangsbild**, siehe unten |
| `bueste-konfig.js` | Person, Ansicht (`links`), Agentenbild mit Visier- und Ausschnittwerten | von Hand |

## Datenschutz

Fietjes Foto bleibt lokal. Es geht an **keinen** externen Dienst, auch nicht als Vorlage für
das Agentenbild. Das Agentenbild entsteht nur aus Text.

## Agentenbild

- Dienst: Gemini-API (bezahlte Stufe), Schlüssel aus der Windows-Benutzervariable
  `GEMINI_API_KEY`; er steht in keiner Datei und in keinem Log.
- Modell: `gemini-3-pro-image` (am 01.12.2026 aus der Modellliste der API gewählt).
- Einstellungen: nur Bildausgabe, Seitenverhältnis 3:4, Größe 1K.
- Aufruf: `python werkzeug/bueste-bild-erzeugen.py muetze <ziel.png>` oder `schal` (zweite
  Fassung mit rot-grünem Strickschal, für Fietje gedacht). Der Prompt steht wörtlich im Skript
  (`BASIS`, `VARIANTEN`): fotorealistische Roboter-Büste frontal, Kopf mittig, Schultern
  angeschnitten, dunkler Hintergrund, glänzendes Visier mit Eiskristall- und Schneeflockengitter,
  dezente Weihnachtsmütze, eisblaue Leuchtakzente, kein Logo, kein Text.

## Stand 01.12.2026: Erzeugung nicht gelungen, Übergangsbild im Einsatz

Die API hat jeden Bildaufruf mit HTTP 402 abgelehnt (Guthaben der Vorauszahlung leer). Kosten
0 USD. Bis dahin liegt ein Übergangsbild im Ordner: der frontale Referenzhelm der
NeuralNautic-Seite (eigenes KI-generiertes Bild) mit einer lokal gezeichneten Mütze, dasselbe
Bild wie im for42-Kalender. Ersetzen, sobald das Guthaben aufgeladen ist:

1. `python werkzeug/bueste-bild-erzeugen.py schal roh.png`
2. Eintrag in `werkzeug/bueste-zuschnitt.json` ergänzen (Ziel
   `images/bueste/agent-links.webp`, zwei Punkte links und rechts der Visiermitte auf
   Augenhöhe), `python werkzeug/bueste-zuschnitt.py werkzeug/bueste-zuschnitt.json`.
3. `visier: [cx, cy, rx, ry]` in `bueste-konfig.js` an das neue Visier anpassen (Anteile von
   Breite und Höhe); dorthin zeichnet das Skript die Eiskristalle. Feinlage über `ausschnitt`.

Ein fertig zugeschnittenes Agentenbild (600 x 720 px, WebP) kann auch direkt unter
`images/bueste/agent-links.webp` abgelegt werden; dann nur die Werte in `bueste-konfig.js` prüfen.

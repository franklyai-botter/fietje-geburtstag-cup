// Scan-Büste: wer gezeigt wird und mit welchem Agentenbild. Nur hier ändern, nicht im Code.
//
// personen: jede Person hat Ansichten (frontal, links, rechts) mit je einem Foto.
//           Fietje hat nur die Ansicht "links" (sein Kopf ist nach links gedreht). Sein Foto hat
//           keine Freistellmaske, es läuft als weiche Vignette aus (werkzeug/bueste-vignette.py).
// agenten:  zu jeder Ansicht das Agentenbild. Hier dieselbe Datei wie im for42-Kalender
//           (public/bueste/agent-links.webp, NN-Helm in der Linksansicht, freigestellt) samt
//           Visiermaske. Neue Fassung: beide Dateien unter demselben Namen austauschen.
//   visier = Maskenbild (Alpha = Visierglas des Helms); dorthin zeichnet scan-bueste.js die
//            Eiskristalle. Es liegt immer deckungsgleich auf dem Agentenbild.
//   lage   = { x, y, b }: linke obere Ecke und Breite des Agentenbilds in Prozent des Felds
//            (600 x 720). Damit sitzt der Helm auf Fietjes Kopf: gleiche Kopfgröße (Scheitel bis
//            Kinn), Augenhöhe auf Augenhöhe. Sitzt eine neue Fassung anders, nur diese drei
//            Zahlen ändern.
// meiden:   was die Büste nie verdecken darf (CSS-Selektoren). Sie rückt dafür nach rechts aus
//           dem Fenster. Bei Text zählt die gesetzte Zeile, sonst der Kasten des Elements.
window.SCAN_BUESTE = {
  ordner: "images/bueste/",
  meiden: ".advent-door, .advent-kopf > *, .advent-post-kopf > *, .advent-post .chat-layout > *",
  agenten: {
    links: { bild: "agent-links.webp", visier: "agent-links-visier.webp", lage: { x: -8, y: 5.3, b: 128 } }
  },
  personen: [
    { id: "fietje", ansichten: { links: "fietje-links.webp" } }
  ]
};

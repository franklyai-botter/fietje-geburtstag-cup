// Scan-Büste: wer gezeigt wird und mit welchem Agentenbild. Nur hier ändern, nicht im Code.
//
// personen: jede Person hat Ansichten (frontal, links, rechts) mit je einem Foto.
//           Fietje hat nur die Ansicht "links". Sein Foto hat keine Freistellmaske, es läuft
//           als weiche Vignette aus (werkzeug/bueste-vignette.py).
// agenten:  zu jeder Ansicht das Agentenbild. Ein neues Agentenbild (600 x 720, WebP mit
//           Alpha) einfach unter demselben Dateinamen ablegen; passt Lage oder Visier nicht,
//           die Werte hier anpassen.
//   visier     = [Mitte x, Mitte y, Radius x, Radius y] als Anteil von Breite/Höhe (weiche
//                Ellipse) oder der Dateiname eines Maskenbilds (Alpha = Visierglas);
//                dorthin zeichnet scan-bueste.js die Eiskristalle.
//   ausschnitt = Agentenbild verschieben (x, y in Prozent) und vergrößern (massstab).
window.SCAN_BUESTE = {
  ordner: "images/bueste/",
  agenten: {
    links: { bild: "agent-links.webp", visier: [0.5, 0.42, 0.2, 0.21], ausschnitt: { x: 0, y: 0, massstab: 1 } }
  },
  personen: [
    { id: "fietje", ansichten: { links: "fietje-links.webp" } }
  ]
};

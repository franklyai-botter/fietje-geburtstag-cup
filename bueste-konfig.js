// Scan-Büste: wer gezeigt wird und mit welchem Agentenbild. Nur hier ändern, nicht im Code.
//
// personen: jede Person hat Ansichten (frontal, links, rechts) mit je einem Foto.
//           Fietje hat nur die Ansicht "links".
// agenten:  zu jeder Ansicht das Agentenbild. Ein neues Agentenbild einfach unter demselben
//           Dateinamen ablegen; passt Ausschnitt oder Visier nicht, die Werte hier anpassen.
//   visier     = [Mitte x, Mitte y, Radius x, Radius y] als Anteil von Rahmenbreite/-höhe;
//                dorthin zeichnet scan-bueste.js die Eiskristalle.
//   ausschnitt = Agentenbild im Rahmen verschieben (x, y in Prozent) und vergrößern (massstab).
window.SCAN_BUESTE = {
  ordner: "images/bueste/",
  agenten: {
    links: { bild: "agent-links.webp", visier: [0.5, 0.42, 0.2, 0.21], ausschnitt: { x: 0, y: 0, massstab: 1 } }
  },
  personen: [
    { id: "fietje", ansichten: { links: "fietje-links.webp" } }
  ]
};

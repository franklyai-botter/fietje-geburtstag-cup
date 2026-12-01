# Fietje Geburtstag Cup

Interaktive Geburtstagsseite zum 15. Geburtstag mit Galerie, Chat, Fietje-Cup-Spielen und Freunde-Highscore.

## Lokal starten

```bash
python -m http.server 8000
```

Dann `http://127.0.0.1:8000/` öffnen.

## Tests

```bash
python test_syntax.py
```

Browser-Tests (Playwright, Server läuft): `python test_advent_browser_ablauf.py`,
`python test_advent_browser_grenzfaelle.py`, `python test_ausgaben_browser.py`,
`python test_hero_kopf_browser.py`. Anderer Port: `FIETJE_TEST_URL=http://127.0.0.1:8031/`.

## Hero-Header des Adventskalenders

Über dem Kalender steht der Bildpaar-Hero der NeuralNautic-Seite mit Fietje und dem Helm mit
Weihnachtsmütze (`hero-kopf.js`, `kern/`, `images/hero/`). Herkunft der Bilder, Ablauf der
Werkzeuge, Modelle und Lizenzen: `werkzeug/hero-kopf.md`.

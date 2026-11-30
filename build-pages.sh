#!/usr/bin/env bash
# Baut die Seite fuer Cloudflare Pages nach dist/ - nur, was der Browser braucht
# (keine Tests, keine Werkzeuge). Pages-Einstellungen:
#   Build command:          bash build-pages.sh
#   Build output directory: dist
# Cloudflare baut in einem frischen Checkout; lokal ueberschreibt cp alte Dateien.
set -euo pipefail
mkdir -p dist
cp index.html app.js advent.js game.js style.css _headers dist/
cp -r images fonts deko dist/
echo "dist: $(find dist -type f | wc -l) Dateien"

#!/usr/bin/env bash
# Baut die Seite fuer Cloudflare Pages nach dist/ - nur, was der Browser braucht
# (keine Tests, keine Werkzeuge). Pages-Einstellungen:
#   Build command:          bash build-pages.sh
#   Build output directory: dist
# Kopiert nur, was im Branch vorhanden ist (master hat z. B. kein advent.js).
# Cloudflare baut in einem frischen Checkout; lokal ueberschreibt cp alte Dateien.
set -euo pipefail
mkdir -p dist
for f in *.html *.js *.css _headers; do
  [ -f "$f" ] && cp "$f" dist/
done
for d in images fonts deko kern; do
  [ -d "$d" ] && cp -r "$d" dist/
done
echo "dist: $(find dist -type f | wc -l) Dateien"

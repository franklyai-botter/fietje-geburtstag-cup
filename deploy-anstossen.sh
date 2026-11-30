#!/usr/bin/env bash
# Startet den Cloudflare-Pages-Build von papey-und-fietey.pages.dev (Branch master)
# aus dem Stand auf GitHub. Noetig, weil die Cloudflare-GitHub-App die Pushes
# dieses Repos nicht automatisch meldet (Projekt "disconnected", 30.11.2026).
# Ablauf: committen -> git push origin HEAD -> bash deploy-anstossen.sh
# Die Hook-Adresse ist ein Geheimnis und liegt nur lokal in .deploy-hook (gitignored).
set -euo pipefail
cd "$(dirname "$0")"
[ -f .deploy-hook ] || { echo "Fehlt: .deploy-hook (Cloudflare > papey-und-fietey > Settings > Deploy Hooks)"; exit 1; }
curl -s -X POST "$(head -n1 .deploy-hook)" | grep -Eq '"success": *true' && echo "Build angestossen" || { echo "Hook fehlgeschlagen"; exit 1; }

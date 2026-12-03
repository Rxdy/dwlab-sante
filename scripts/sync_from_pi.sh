#!/usr/bin/env bash
# Rapatrie les captures RPPS du Raspberry Pi vers ce dépôt (SSH ; hôte donné par la variable PI_HOST).
# - archive_rpps/ : copie les dossiers/fichiers absents en local, n'écrase ni ne supprime rien.
# - manifeste du Pi : ajouté à data/manifest.csv pour les lignes absentes (clé : date + fichier).
# Usage : PI_HOST=<alias-ssh> scripts/sync_from_pi.sh
# Note : Tailscale SSH peut redemander une validation (lien affiché) ; à lancer à la main.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
HOST="${PI_HOST:?définir PI_HOST (alias SSH du Raspberry Pi)}"; REMOTE="${PI_REMOTE:-dwlab/data}"
mkdir -p "$ROOT/data/archive_rpps"
rsync -a --ignore-existing --info=stats1 "$HOST:$REMOTE/archive_rpps/" "$ROOT/data/archive_rpps/"
tmp="$(mktemp)"; trap 'rm -f "$tmp"' EXIT; scp -q "$HOST:$REMOTE/manifest.csv" "$tmp"
[ -f "$ROOT/data/manifest.csv" ] || head -n 1 "$tmp" > "$ROOT/data/manifest.csv"
added=0
while IFS= read -r line; do
  key="$(echo "$line" | cut -d, -f1,2)"
  grep -qF "$key," "$ROOT/data/manifest.csv" || { echo "$line" >> "$ROOT/data/manifest.csv"; added=$((added+1)); }
done < <(tail -n +2 "$tmp")
rm -f "$tmp"
echo "manifeste : $added ligne(s) ajoutée(s)"

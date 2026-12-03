#!/usr/bin/env bash
# Capture RPPS : télécharge les 3 fichiers du jour dans data/archive_rpps/AAAA-MM-JJ/
# et ajoute une ligne par fichier à data/manifest.csv (date, taille, empreinte, URL, date source).
#
# Usage : scripts/capture_rpps.sh [AAAA-MM-JJ]
# Ne planifie rien : à lancer à la main ou depuis cron (voir README de data/).
#
# Choix : on prend le Parquet de data.gouv (hydra) quand il existe (6x plus léger),
# sinon le txt officiel. Les formats ne sont pas encore prouvés équivalents :
# la colonne "format" du manifeste garde la trace de ce qui a été capturé.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATE="${1:-$(date +%F)}"
DEST="$ROOT/data/archive_rpps/$DATE"
MANIFEST="$ROOT/data/manifest.csv"
DATASET="69025e6c73d1f9b79ca3c365"
HYDRA="https://hydra.s3.rbx.io.cloud.ovh.net/parquet"

declare -A RES=(
  [ps-libreacces-personne-activite]="fffda7e9-0ea2-4c35-bba0-4496f3af935d"
  [ps-libreacces-dipl-autexerc]="41ae70ac-90c8-4c4e-8644-4ef1b100f045"
  [ps-libreacces-savoirfaire]="fb55f15f-bd61-4402-b551-51ef387f2fab"
)

mkdir -p "$DEST"
[ -f "$MANIFEST" ] || echo "date_capture,fichier,format,octets,sha256,url_source,last_modified_source,modifie_vs_precedent" > "$MANIFEST"

for name in "${!RES[@]}"; do
  id="${RES[$name]}"
  if ls "$DEST/$name".* >/dev/null 2>&1; then
    echo "déjà capturé : $name ($DATE)"; continue
  fi

  url="$HYDRA/$id.parquet"; fmt="parquet"; out="$DEST/$name.parquet"
  hdr="$(mktemp)"
  code="$(curl -sS -L -m 900 -D "$hdr" -o "$out.part" -w '%{http_code}' "$url" || echo 000)"

  if [ "$code" != "200" ]; then
    rm -f "$out.part"
    # repli : URL du txt officiel lue via l'API data.gouv (python en mode isolé)
    url="$(curl -sS -m 60 "https://www.data.gouv.fr/api/1/datasets/$DATASET/" \
      | python3 -I -c "import json,sys; d=json.load(sys.stdin); print(next(r['url'] for r in d['resources'] if r['id']=='$id'))")"
    fmt="txt"; out="$DEST/$name.txt"
    code="$(curl -sS -L -m 1800 -D "$hdr" -o "$out.part" -w '%{http_code}' "$url")"
    [ "$code" = "200" ] || { echo "ÉCHEC $name (HTTP $code)" >&2; rm -f "$out.part" "$hdr"; continue; }
  fi

  mv "$out.part" "$out"
  lm="$(grep -i '^last-modified:' "$hdr" | tail -1 | cut -d' ' -f2- | tr -d '\r')"
  rm -f "$hdr"
  size="$(stat -c %s "$out")"; sha="$(sha256sum "$out" | cut -d' ' -f1)"
  # indicateur de changement : empreinte SHA-256 comparée à la capture précédente du même fichier
  prev="$(grep "archive_rpps/[0-9-]*/$name\." "$MANIFEST" | grep -v "archive_rpps/$DATE/" | tail -1 | cut -d, -f5 || true)"
  if [ -z "$prev" ]; then chg="premiere_capture"; elif [ "$prev" = "$sha" ]; then chg="non"; else chg="oui"; fi
  echo "$DATE,archive_rpps/$DATE/$(basename "$out"),$fmt,$size,$sha,$url,\"$lm\",$chg" >> "$MANIFEST"
  echo "capturé : $name ($fmt, $size octets, modifié : $chg)"
done

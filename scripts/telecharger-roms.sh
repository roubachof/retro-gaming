#!/bin/bash
# Télécharge les ROMs sélectionnées depuis planetemu.net vers ~/ROMs/<plateforme>/<jeu>/
#
# Usage : scripts/telecharger-roms.sh <selection.tsv> [ids.tsv]
#   selection.tsv : catégorie \t slug \t plateforme \t jeu (un dossier par jeu)
#   ids.tsv       : slug \t id planetemu (cache produit via r.jina.ai, voir docs/roms-planetemu.md)
#                   Sans ce fichier, l'id est extrait de la page de la ROM (plus lent, plus de requêtes).
#
# Idempotent : les jeux déjà téléchargés sont ignorés. Les ROM sets Neo Geo
# restent zippés pour FBNeo ; les autres jeux sont dézippés dans leur dossier.
# Le site (Cloudflare) peut renvoyer 403 « Just a moment... » : le script attend puis réessaie.
set -u
BASE="https://www.planetemu.net"
ROMS="$HOME/ROMs"
SELECTION="${1:?usage: telecharger-roms.sh <selection.tsv> [ids.tsv]}"
IDS="${2:-}"
LOG="${LOG:-/tmp/telecharger-roms.log}"
: > "$LOG"

get_id() { # $1=catégorie $2=slug -> id sur stdout
  local cat="$1" slug="$2" id="" html attempt
  if [ -n "$IDS" ] && [ -f "$IDS" ]; then
    id=$(awk -F'\t' -v s="$slug" '$1==s{print $2; exit}' "$IDS")
  fi
  [ -n "$id" ] && { echo "$id"; return; }
  for attempt in 1 2 3; do
    html=$(curl -sL "$BASE/rom/$cat/$slug")
    echo "$html" | grep -q 'downloadForm' && break
    sleep $((attempt * 5))
  done
  echo "$html" | grep -oE 'name="id" value="[0-9]+"' | grep -oE '[0-9]+' | head -1
}

while IFS=$'\t' read -r cat slug platform game; do
  [ -z "$cat" ] && continue
  dest="$ROMS/$platform/$game"
  if [ "$platform" = "neogeo" ]; then
    # FBNeo attend le ROM set zippé sous son nom d'origine.
    if [ -f "$dest/$slug.zip" ]; then
      echo "SKIP  [$platform/$game] déjà présent" | tee -a "$LOG"
      continue
    fi
  elif [ -d "$dest" ] && [ -n "$(ls -A "$dest" 2>/dev/null)" ]; then
    echo "SKIP  [$platform/$game] déjà présent" | tee -a "$LOG"
    continue
  fi
  id=$(get_id "$cat" "$slug")
  if [ -z "$id" ] || [ "$id" = "FAIL" ]; then echo "ERREUR id: $slug" | tee -a "$LOG"; continue; fi
  mkdir -p "$dest"
  tmpzip=$(mktemp /tmp/peXXXX.zip)
  ok=""
  for attempt in $(seq 1 40); do
    code=$(curl -sL -X POST "$BASE/download/rom" -d "id=$id" -o "$tmpzip" -w "%{http_code}")
    if [ "$code" = "200" ] && unzip -tq "$tmpzip" >/dev/null 2>&1; then ok=1; break; fi
    echo "  tentative $attempt ($code) $slug" >> "$LOG"
    sleep 60
  done
  if [ -z "$ok" ]; then echo "ERREUR telechargement: $slug" | tee -a "$LOG"; rm -f "$tmpzip"; continue; fi
  if [ "$platform" = "neogeo" ]; then
    mv "$tmpzip" "$dest/$slug.zip" && echo "OK  [$platform/$game] $slug.zip (archive conservée)" | tee -a "$LOG"
  else
    unzip -o -q "$tmpzip" -d "$dest" && echo "OK  [$platform/$game] $slug" | tee -a "$LOG"
  fi
  rm -f "$tmpzip"
  sleep 2
done < "$SELECTION"

echo "---"
echo "OK : $(grep -c '^OK' "$LOG") / $(wc -l < "$SELECTION" | tr -d ' ')   (SKIP : $(grep -c '^SKIP' "$LOG"))"
#!/bin/bash
# Extrait l'id de chaque page de ROM via le proxy r.jina.ai (contourne le
# challenge Cloudflare 403) et l'ajoute au cache d'ids (slug \t id).
#
# Usage : scripts/ids-via-jina.sh <selection.tsv> <ids.tsv>
#   Les slugs déjà présents dans <ids.tsv> sont ignorés (reprise idempotente).
#   Pas de formulaire sur la page (DMCA) → id FAIL.
set -u
SEL="${1:?usage: ids-via-jina.sh <selection.tsv> <ids.tsv>}"
IDS="${2:?usage: ids-via-jina.sh <selection.tsv> <ids.tsv>}"
[ -f "$IDS" ] || : > "$IDS"

while IFS=$'\t' read -r cat slug platform game; do
  [ -z "$cat" ] && continue
  existing=$(awk -F'\t' -v s="$slug" '$1==s{print $2; exit}' "$IDS" 2>/dev/null)
  if [ -n "$existing" ]; then echo "CACHE $slug -> $existing"; continue; fi
  id=""
  for attempt in 1 2 3 4; do
    html=$(curl -sL --max-time 60 -H "X-Return-Format: html" \
      "https://r.jina.ai/https://www.planetemu.net/rom/$cat/$slug")
    id=$(printf '%s' "$html" | grep -oE 'name="id" value="[0-9]+"' | grep -oE '[0-9]+' | head -1)
    [ -n "$id" ] && break
    echo "  tentative $attempt (pas d'id) $slug" >&2
    sleep $((attempt * 5))
  done
  [ -z "$id" ] && id="FAIL"
  printf '%s\t%s\n' "$slug" "$id" >> "$IDS"
  echo "$slug -> $id"
  sleep 2
done < "$SEL"
#!/usr/bin/env bash
# Open Food Facts / Open Beauty Facts verisini ve taksonomileri indirir.
set -euo pipefail
cd "$(dirname "$0")/../data/raw" 2>/dev/null || { mkdir -p "$(dirname "$0")/../data/raw"; cd "$(dirname "$0")/../data/raw"; }
for t in additives allergens ingredients; do
  curl -sL -o "$t.json" "https://static.openfoodfacts.org/data/taxonomies/$t.json"
done
# İngilizce konuşulan ülkelerden ilk 150k ürün (akış halinde, tüm dosya indirilmez)
curl -sL https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz | gunzip -c 2>/dev/null \
  | cut -f1,11,41,43,46,49,56 \
  | awk -F'\t' 'NR==1 || ($4!="" && ($3 ~ /en:united-states|en:united-kingdom|en:canada|en:australia|en:ireland|en:new-zealand/))' \
  | head -150001 > off_food_en.tsv || true
curl -sL https://static.openbeautyfacts.org/data/en.openbeautyfacts.org.products.csv.gz | gunzip -c > obf_full.tsv
wc -l off_food_en.tsv obf_full.tsv

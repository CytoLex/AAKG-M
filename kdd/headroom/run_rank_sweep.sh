#!/bin/sh
# Rank-warped targets versus plain targets, with per-scheme prediction export.
set -e
R="$AAKG_DATA"
A="$R/cytolex-aakg-ablation-1103-v1"
OUT="$R/rank3"
mkdir -p "$OUT"
export AAKG_BUNDLE="$A/data/oof_bundle.csv.gz"
python3 "$(dirname "$0")/patch_rank_target.py" "$A/esm_ladder.py" "$OUT/esm_rank.py"
for V in l3 l4; do
  python3 "$OUT/esm_rank.py" --variant "$V" --src site --alpha 0.0 --rank-target --seed 1 --epochs 30 \
    --out "$OUT/${V}_rank.json" --dump "$OUT/pred_${V}_rank.csv" > "$OUT/log_${V}.txt" 2>&1
  echo "$V + rank target:"; grep official "$OUT/log_${V}.txt" | tail -1
done
python3 "$OUT/esm_rank.py" --variant l3 --src site --alpha 0.0 --seed 1 --epochs 30 \
  --out "$OUT/l3_plain.json" --dump "$OUT/pred_l3_plain.csv" > "$OUT/log_l3p.txt" 2>&1
echo "l3 plain:"; grep official "$OUT/log_l3p.txt" | tail -1

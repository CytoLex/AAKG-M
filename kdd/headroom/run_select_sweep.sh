#!/bin/sh
# Rank-oriented model selection against the fixed 30-epoch schedule that produced the shipped expert.
set -e
R="$AAKG_DATA"
A="$R/cytolex-aakg-ablation-1103-v1"
OUT="$R/select"
mkdir -p "$OUT"
export AAKG_BUNDLE="$A/data/oof_bundle.csv.gz"
python3 "$(dirname "$0")/patch_rank_select.py" "$A/esm_ladder.py" "$OUT/esm_select.py"
run () {
  V=$1; RT=$2; SEL=$3; TAG=$4
  python3 "$OUT/esm_select.py" --variant "$V" --src site --alpha 0.0 --seed 1 --epochs 30 \
    $RT $SEL --out "$OUT/$TAG.json" --dump "$OUT/pred_$TAG.csv" > "$OUT/log_$TAG.txt" 2>&1
  printf '%s: ' "$TAG"; grep official "$OUT/log_$TAG.txt" | tail -1
}
run l3 ""              ""        l3_fixed
run l3 ""              "--select" l3_select
run l3 "--rank-target" ""        l3_rank_fixed
run l3 "--rank-target" "--select" l3_rank_select
run l4 "--rank-target" "--select" l4_rank_select

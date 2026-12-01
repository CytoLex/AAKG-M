#!/bin/sh
# Self-contained single-backbone variants: AMK and D only, no external model in the loop.
#
# The published default is backbone=Kermut, residual=AMK, which needs Kermut's prediction table at inference. These
# configurations use only our own two structural components, so the resulting model has no external dependency.
#
# Usage: sh run_selfcontained.sh   (needs $AAKG_ROOT pointing at cytolex-amk-full197-20261029-v1)
set -e
ROOT="${AAKG_ROOT:?set AAKG_ROOT to cytolex-amk-full197-20261029-v1}"
OUT="$ROOT/analysis/selfcontained"
mkdir -p "$OUT"
cd "$ROOT"

report () {
  python3 - "$1" <<'PY'
import json, os, sys
tag = sys.argv[1]
f = os.path.join(os.environ.get("OUT", ""), tag, "result.json")
if not os.path.exists(f):
    print(f"  {tag}: no result.json"); raise SystemExit
d = json.load(open(f))
off = d.get("official", {})
print(f"  {tag}: " + ", ".join(f"{k}={v:.6f}" for k, v in off.items()))
print(f"  gate mean {d.get('gate_mean', float('nan')):.4f} sd {d.get('gate_sd', float('nan')):.4f}")
PY
}

for cfg in "AMK D mlp" "D AMK mlp" "AMK D linear"; do
  set -- $cfg
  TAG=$(echo "$1_$2_$3" | tr 'A-Z' 'a-z')
  echo "=== $TAG (backbone=$1 residual=$2 gate=$3) ==="
  OUT="$OUT" python3 single_backbone.py --backbone "$1" --residual "$2" --model "$3" \
    --seed 1 --out "$OUT/$TAG" > "$OUT/$TAG.log" 2>&1 || echo "  FAILED, see $OUT/$TAG.log"
  OUT="$OUT" report "$TAG"
done

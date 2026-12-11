"""At a fixed experimental budget, does the ranking beat Kermut's ranking?

The paper's shortlist analysis is against a random ordering. The question a laboratory asks is whether switching to this model buys a
better set of candidates than staying with the baseline, at the same budget on the same folds. This needs the baseline's per-variant
predictions, which are searched for before the comparison runs.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
BASELINE = Path(sys.argv[1]) if len(sys.argv) > 1 else None
BUDGETS = (10, 20, 50)

ours = pd.concat([pd.read_csv(f) for f in sorted((R / "kdd_out").glob("pred_*.csv"))], ignore_index=True)
print(f"ours: {len(ours)} rows | {ours.assay.nunique()} assays", flush=True)
if BASELINE is None or not BASELINE.is_file():
    print("no baseline prediction file given or found", flush=True)
    raise SystemExit(1)
base = pd.read_csv(BASELINE)
print(f"baseline: {len(base)} rows | columns {list(base.columns)[:8]}", flush=True)
print("BASELINE_LOADED", flush=True)

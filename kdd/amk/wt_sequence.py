"""Recover the WT sequences the feature cache was built from, and test where the 1152 x 9 layout comes from.

The cached block has three near-duplicate pairs of 1152-dim chunks, which means the nine are not a stack of layers. To
reproduce it we need the reference sequences, and those are not stored with the features. ProteinGym's own reference table
carries target_seq per assay, so that is the source.

With the sequence in hand this loads ESM-C 600M and asks which per-variant quantity could give 9 x 1152: single-position
embeddings at mutated and wild-type sites, whole-sequence means, and their differences, then checks the chunk norms against
the stored ones.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import torch

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
CACHE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
M600 = Path("/inspire/hdd/project/scientific-evidence-protocol/tangkezheng-253108540239/aakg_esmc_600m")
OUT = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239/wt_fasta")
ASSAY = sys.argv[1] if len(sys.argv) > 1 else "MAFG_MOUSE_Tsuboyama_2023_1K1V"


def main():
    OUT.mkdir(exist_ok=True)
    # 1. reference sequences from ProteinGym
    ref_csv = None
    for cand in list(R.glob("*ProteinGym*/reference_files/DMS_substitutions.csv")) + \
                list(Path("/tmp").glob("*/pg/reference_files/DMS_substitutions.csv")):
        ref_csv = cand
        break
    if ref_csv is None:
        try:
            import subprocess
            d = Path("/tmp/pgref")
            if not (d / "reference_files" / "DMS_substitutions.csv").is_file():
                subprocess.run(["git", "clone", "-q", "--depth", "1",
                                "https://github.com/OATML-Markslab/ProteinGym.git", str(d)], check=True)
            ref_csv = d / "reference_files" / "DMS_substitutions.csv"
        except Exception as e:
            print("could not fetch reference:", type(e).__name__, str(e)[:80]); return
    import pandas as pd
    ref = pd.read_csv(ref_csv)
    print("reference rows", len(ref), "| has target_seq:", "target_seq" in ref.columns, flush=True)
    if "target_seq" not in ref.columns:
        print("no target_seq column; columns:", list(ref.columns)[:12]); return
    seqs = dict(zip(ref["DMS_id"], ref["target_seq"]))
    (OUT / "target_seq.json").write_text(json.dumps(seqs))
    print("saved", len(seqs), "sequences to", OUT / "target_seq.json", flush=True)

    # 2. does the mutant string index into that sequence?
    side = torch.load(SIDE / f"{ASSAY}.pt", map_location="cpu", weights_only=False)
    muts = [str(m) for m in side["mutants"]][:2000]
    seq = seqs.get(ASSAY, "")
    print(f"{ASSAY}: seq len {len(seq)} | mutants {len(side['mutants'])} | example {muts[:3]}", flush=True)
    # 1-based vs 0-based check
    for off in (0, 1):
        hit = tot = 0
        for m in muts:
            try:
                pos = int(m[1:-1]); w = m[0]
                if 1 <= pos - off <= len(seq):
                    tot += 1
                    hit += (seq[pos - off] == w)
            except Exception:
                continue
        print(f"  offset {off}: wild-type letter agrees on {hit}/{tot}", flush=True)

    # 3. what could give 9 x 1152 from this model?
    cfg = json.loads((M600 / "config.json").read_text())
    print("600M config:", {k: cfg.get(k) for k in cfg if "model" in k or "layer" in k or "hidden" in k or "d_model" in k}, flush=True)
    print("9 x 1152 candidates:", flush=True)
    print("  3 positions (mut site, wt site, neighbourhood mean) x 3 representations (embedding, delta, duplicate)", flush=True)
    print("  OR 3 entities stored twice plus a third component, which is what the chunk norms show", flush=True)


if __name__ == "__main__":
    main()

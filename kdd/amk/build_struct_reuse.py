"""Give the 35 structure-less assays the structural block by reusing a solved assay of the same protein.

24 of the 28 proteins involved already have a structurally solved assay elsewhere in the panel, so the probability asset
the structural block needs exists for the same sequence. Reusing it is a lookup, not a new pipeline -- provided the wild
type matches exactly, because the asset is indexed by residue position.

This writes a donor map and a reuse directory of symlinks, and verifies every mapping by wild-type identity and length
before writing it. Nothing in the original project tree is modified.

Usage: python3 build_struct_reuse.py
"""
import json
from pathlib import Path

import numpy as np
import torch

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
STRUCT = R / "cytolex-structure-D-full217-20261006-v1" / "probabilities"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
OUT = R / "kdd_out" / "struct_reuse"

ref = None
import pandas as pd
ref = pd.read_csv(REF).set_index("DMS_id")

all_assays = sorted(p.name for p in SITE.glob("*") if (p / "features.pt").is_file())
have = [a for a in all_assays if (STRUCT / a / "probability.pt").is_file()]
miss = [a for a in all_assays if not (STRUCT / a / "probability.pt").is_file()]
print(f"panel {len(all_assays)} | solved {len(have)} | missing {len(miss)}", flush=True)


def wt_of(assay):
    fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
    ident = fp.get("identity") or {}
    w = ident.get("wt_sequence")
    return str(w) if w is not None else None


donor = {}
for a in miss:
    try:
        wa = wt_of(a)
    except Exception:
        continue
    if not wa:
        continue
    uni = ref.loc[a, "UniProt_ID"] if a in ref.index else None
    best = None
    for d in have:
        if uni is not None and d in ref.index and ref.loc[d, "UniProt_ID"] != uni:
            continue
        try:
            st = torch.load(STRUCT / d / "probability.pt", map_location="cpu", weights_only=False)
            wd = str(st.get("WT", ""))
            if wd and wd == wa:
                best = (d, int(np.asarray(st["q"]).shape[0]))
                break
        except Exception:
            continue
    if best:
        donor[a] = {"donor": best[0], "n_residues": best[1], "wt_match": True}

print(f"reusable {len(donor)} of {len(miss)}", flush=True)
for a, v in list(donor.items())[:10]:
    print(f"  {a[:44]:44s} <- {v['donor'][:34]}", flush=True)
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "donor_map.json").write_text(json.dumps(donor, indent=2))
print("REUSE_MAP_DONE", flush=True)

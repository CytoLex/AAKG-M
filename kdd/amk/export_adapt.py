"""Train the cross-assay adapted projection once and export the hidden features per assay.

The projection needs one pass over the pooled labels and then is frozen, so exporting its output as a cache lets the
selection script treat it like any other block without retraining.

Writes <out>/adapt_feats/<assay>.npz with `mutant` and `emb` (n, 128) in the same order as the compact per-site file.
"""
import hashlib
import os
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

R = "/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239"
SITE2 = f"{R}/cytolex-aakg-s-1030-v1/emb650_site217"
PREFIX = "adaptprot" if os.environ.get("AAKG_PROT") else "adapt"
OUT = Path(f"{R}/kdd_out/{PREFIX}feats{sys.argv[1] if len(sys.argv) > 1 else 0}")
DEV = "cuda" if torch.cuda.is_available() else "cpu"
NG, HIDDEN, OUTD, EPOCHS, SEED = 4, 512, 128, 2, int(sys.argv[1]) if len(sys.argv) > 1 else 0


REF = f"{R}/cytolex-aakg-ablation-1103-v1/ref_slim.csv"
import pandas as _pd
_ref = _pd.read_csv(REF).set_index("DMS_id")


def grp(a):
    """Group by PROTEIN, not by assay. 217 assays span 186 UniProt entries, so an assay-disjoint split can put the same
    protein on both sides and leak the very relationship the projection is meant to transfer."""
    up = _ref.loc[a, "UniProt_ID"] if a in _ref.index else a
    return int(hashlib.md5((str(up) + str(SEED)).encode()).hexdigest(), 16) % NG


class Proj(nn.Module):
    def __init__(self, d):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(d, HIDDEN), nn.GELU(), nn.Dropout(0.1), nn.Linear(HIDDEN, OUTD))

    def hidden(self, x):
        return self.net[1](self.net[0](x))

    def forward(self, x):
        return self.net(x)


def main():
    torch.manual_seed(1234 + SEED)
    names = sorted(p.stem for p in Path(SITE2).glob("*.npz"))
    data = {}
    for a in names:
        d = np.load(f"{SITE2}/{a}.npz", allow_pickle=True)
        y = np.asarray(d["DMS_score"], float)
        if len(y) < 60:
            continue
        data[a] = {"x": torch.from_numpy(np.asarray(d["emb"], np.float32)),
                   "y": torch.tensor((y - y.mean()) / (y.std() + 1e-12), dtype=torch.float32),
                   "mut": np.asarray(d["mutant"]).astype(str)}
    keys = sorted(data)
    d_in = int(data[keys[0]]["x"].shape[1])
    print(f"assays {len(keys)} | dims {d_in} | seed {SEED}", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    proj = {}
    for g in range(NG):
        tr = [a for a in keys if grp(a) != g]
        m = Proj(d_in).to(DEV)
        opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=1e-4)
        for ep in range(EPOCHS):
            for a in tr:
                d = data[a]
                if len(d["y"]) < 60:
                    continue
                x = d["x"].to(DEV)
                x = (x - x.mean(0)) / (x.std(0) + 1e-6)
                y = d["y"].to(DEV)
                for s in range(0, len(y), 2048):
                    loss = nn.functional.mse_loss(m(x[s:s + 2048]).mean(1), y[s:s + 2048])
                    opt.zero_grad(); loss.backward(); opt.step()
        m.eval()
        proj[g] = m
        print(f"  group {g}: {len(tr)} assays", flush=True)
    for a in keys:
        with torch.no_grad():
            x = data[a]["x"].to(DEV)
            x = (x - x.mean(0)) / (x.std(0) + 1e-6)
            h = proj[grp(a)].hidden(x).cpu().numpy().astype(np.float32)
        np.savez_compressed(OUT / f"{a}.npz", mutant=data[a]["mut"], emb=h)
    print(f"wrote {len(keys)} feature files to {OUT}", flush=True)
    print("EXPORT_ADAPT_DONE", flush=True)


if __name__ == "__main__":
    main()

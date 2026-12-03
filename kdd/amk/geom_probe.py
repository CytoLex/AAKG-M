"""Check whether the PDB residue numbering matches the positions the DMS files use.

The geometry block is only meaningful if a mutated site's index means the same residue in both. The PDB is numbered by
the depositor; the DMS files are numbered by the assay. This compares them directly using the wild-type amino acid, which
is available on both sides, and reports the offset that makes them agree.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
PDB = R / "cytolex-aakg-s-1030-v1" / "pdb217"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
AA = "ACDEFGHIKLMNPQRSTVWY"
THREE = {"ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C", "GLN": "Q", "GLU": "E", "GLY": "G",
         "HIS": "H", "ILE": "I", "LEU": "L", "LYS": "K", "MET": "M", "PHE": "F", "PRO": "P", "SER": "S",
         "THR": "T", "TRP": "W", "TYR": "Y", "VAL": "V"}


def pdb_ca(path):
    """(resnum -> CA xyz, resnum -> one-letter) for the first chain present."""
    coords, seq, chain = {}, {}, None
    for line in open(path):
        if not line.startswith("ATOM") or " CA " not in line:
            continue
        ch = line[21]
        if chain is None:
            chain = ch
        if ch != chain:
            continue
        try:
            rn = int(line[22:26])
            coords[rn] = tuple(float(line[30 + 8 * i:38 + 8 * i]) for i in range(3))
            seq[rn] = THREE.get(line[17:20].strip(), "X")
        except Exception:
            continue
    return coords, seq


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    ref = pd.read_csv(REF)
    rows = []
    for _, r in ref.head(n).iterrows():
        assay, uni = r["DMS_id"], r["UniProt_ID"]
        p = PDB / f"{uni}.pdb"
        if not p.is_file():
            rows.append((assay, "no pdb", None, 0, 0)); continue
        coords, seq = pdb_ca(p)
        s = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
        muts = [str(m) for m in s["mutants"]]
        # the DMS side of the map: position -> wild-type letter, taken from the mutant strings and the integer wt code
        wtpos = {}
        for m in muts[:5000]:
            try:
                pos = int(m[1:-1]); w = m[0]
                wtpos[pos] = w
            except Exception:
                continue
        # score the identity mapping and the best constant offset
        def agree(off):
            hit = sum(1 for pos, w in wtpos.items() if seq.get(pos + off) == w)
            return hit / max(len(wtpos), 1)
        best_off, best = 0, -1.0
        pdb_lo, pdb_hi = min(seq), max(seq)
        for off in range(-pdb_lo + 1, max(1, (max(wtpos) if wtpos else 0) + 5)):
            a = agree(off)
            if a > best:
                best, best_off = a, off
        rows.append((assay, f"pdb {len(seq)} res", best_off, round(best, 3), len(wtpos)))
    df = pd.DataFrame(rows, columns=["assay", "pdb", "best offset", "agreement", "dms positions"])
    pd.set_option("display.width", 160)
    print(df.to_string(index=False))
    print("\nmean agreement at the best offset:", round(df.agreement.mean(), 3))


if __name__ == "__main__":
    main()

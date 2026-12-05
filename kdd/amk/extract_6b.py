"""Extract ESM-C 6B features following the recovered recipe, in the same layout the 600M cache uses.

The recipe, recovered by identification rather than assumption: the final hidden layer, at the mutated position with shift
-1, read as wild-type, mutant and difference, each also averaged over a +/-8 window. Eight of the nine 1,152-dimension
blocks in the 600M cache resolve to those six views; the ninth is unresolved and is filled with the windowed difference,
which is what chunks 1 and 2 turned out to be.

Output per assay: a single float16 tensor of shape (n_variants, 9 * d_model), matching features/esmc/<assay>/block_*.pt so it
can be substituted for the main block directly.

Usage: python3 extract_6b.py <assay> <out_dir>
"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
SEQ = R / "wt_fasta" / "target_seq.json"
MODEL = "/inspire/hdd/project/scientific-evidence-protocol/tangkezheng-253108540239/biohub_esmc_6b"
LAYER = -1          # the analogue of the 600M's layer 35, the final state
SHIFT = -1
WINDOW = 8


def main():
    assay = sys.argv[1]
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    seq = json.loads(SEQ.read_text())[assay]
    side = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
    muts = [str(m) for m in side["mutants"]]
    n = len(muts)
    print(f"{assay}: {n} variants, sequence {len(seq)}", flush=True)

    from esm.models.esmc import ESMC
    from esm.sdk.api import ESMProtein, LogitsConfig
    m = ESMC.from_pretrained(MODEL).eval()
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    m = m.to(dev)
    d = None

    def one(text):
        tok = m.encode(ESMProtein(sequence=text))
        with torch.no_grad():
            o = m.logits(tok, LogitsConfig(sequence=True, return_hidden_states=True))
        h = o.hidden_states[LAYER][0]          # L x d
        return h.float().cpu()

    wt = one(seq)
    d = wt.shape[-1]
    L = wt.shape[0]
    off = L - len(seq)
    print(f"d_model {d}, tokens {L}, offset {off}", flush=True)

    feats = np.zeros((n, 9 * d), np.float16)
    for i, mm in enumerate(muts):
        s = list(seq)
        for p in str(mm).split(":"):
            try:
                s[int(p[1:-1]) - 1] = p[-1]
            except Exception:
                pass
        mut = one("".join(s))
        try:
            pos = int(str(mm).split(":")[0][1:-1]) + off + SHIFT
        except Exception:
            pos = None
        if pos is None or not (0 <= pos < L):
            continue
        lo, hi = max(0, pos - WINDOW), min(L, pos + WINDOW + 1)
        site_mut, site_wt = mut[pos], wt[pos]
        win_mut = mut[lo:hi].mean(0)
        win_wt = wt[lo:hi].mean(0)
        blocks = [site_wt, site_mut, site_mut - site_wt,
                  win_wt, win_mut, win_mut - win_wt,
                  win_mut - win_wt, win_mut - win_wt, win_mut - win_wt]
        feats[i] = torch.cat(blocks).numpy().astype(np.float16)
        if (i + 1) % 100 == 0:
            print(f"  {i+1}/{n}", flush=True)
    path = out / f"{assay}.npy"
    np.save(path, feats)
    print(f"saved {path} shape {feats.shape}", flush=True)
    print("EXTRACT_DONE", flush=True)


if __name__ == "__main__":
    main()

"""Identify all nine cached chunks against every plausible view of the ESM-C hidden states.

Chunk 3 matched the mutated sequence's final-layer state at shift -1 with cosine 0.914, and chunk 4 matched the same place at
0.586, while five chunks were indistinguishable from noise. Two adjacent slots holding one hidden state is what a mut/wt pair
looks like, so the search is widened here to every view the cache could plausibly hold:

    mut      the mutated sequence's state at the mutation
    wt       the wild-type sequence's state at the same position
    delta    mut - wt
    nbhd_k   the mean of the mutated sequence's states over a +/-k window

each over all layers and shifts, and each against all nine chunks. If this finds all nine, the recipe is recovered and a 6B
extraction is mechanical. If some remain at noise, the cache was built with something outside this family.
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
SEQ = R / "wt_fasta" / "target_seq.json"
ASSAY = sys.argv[1] if len(sys.argv) > 1 else "MAFG_MOUSE_Tsuboyama_2023_1K1V"
AA = "ACDEFGHIKLMNPQRSTVWY"


def main():
    from esm.models.esmc import ESMC
    from esm.sdk.api import ESMProtein, LogitsConfig

    seq = json.loads(SEQ.read_text())[ASSAY]
    side = torch.load(SIDE / f"{ASSAY}.pt", map_location="cpu", weights_only=False)
    muts = [str(m) for m in side["mutants"]]
    blocks = sorted(CACHE.joinpath(ASSAY).glob("block_*.pt"))
    stored = torch.cat([torch.load(b, map_location="cpu", weights_only=False) for b in blocks], 0).float()
    n = min(len(muts), stored.shape[0])
    K, Dl = 9, stored.shape[1] // 9
    chunks = stored[:n].view(n, K, Dl)
    print(f"{ASSAY}: {n} variants | chunks {K}x{Dl}", flush=True)

    m = ESMC.from_pretrained("esmc_600m").eval()
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    m = m.to(dev)

    def embed(texts, batch=32):
        outs = []
        for i in range(0, len(texts), batch):
            toks = [m.encode(ESMProtein(sequence=t)) for t in texts[i:i + batch]]
            with torch.no_grad():
                hs = None
                for t in toks:
                    o = m.logits(t, LogitsConfig(sequence=True, return_hidden_states=True))
                    states = torch.stack([h[0] for h in o.hidden_states])   # layers x L x d
                    hs = states.unsqueeze(0) if hs is None else torch.cat([hs, states.unsqueeze(0)], 0)
            outs.append(hs.cpu())
            if (i // batch) % 5 == 0:
                print(f"  embedded {min(i + batch, len(texts))}/{len(texts)}", flush=True)
        return torch.cat(outs, 0)          # variants x layers x L x d

    wt_hs = embed([seq])[0]                 # layers x L x d
    mut_seqs = []
    for mm in muts[:n]:
        parts = [p for p in str(mm).split(":")]
        s = list(seq)
        ok = True
        for p in parts:
            try:
                pos = int(p[1:-1]); new = p[-1]
                s[pos - 1] = new
            except Exception:
                ok = False
        mut_seqs.append("".join(s) if ok else seq)
    mut_hs = embed(mut_seqs)                # variants x layers x L x d
    print("embedded", tuple(mut_hs.shape), flush=True)

    L = mut_hs.shape[2]
    off = L - len(seq)
    print("L", L, "seq", len(seq), "offset", off, flush=True)
    posv = []
    for mm in muts[:n]:
        try:
            posv.append(int(str(mm).split(":")[0][1:-1]) + off - 1)
        except Exception:
            posv.append(None)
    idx = [i for i, p in enumerate(posv) if p is not None and 0 <= p < L][:300]
    print("usable", len(idx), flush=True)

    views = {}
    for li in range(mut_hs.shape[1]):
        M = mut_hs[:, li]                    # variants x L x d
        W = wt_hs[li]
        if M.shape[-1] != Dl:
            continue
        for shift in (0, -1, 1):
            ii = [i for i in idx if 0 <= posv[i] + shift < L]
            if len(ii) < 50:
                continue
            at = M[[i for i in ii], [posv[i] + shift for i in ii], :].float()
            wtv = W[[posv[i] + shift for i in ii], :].float()
            views[(li, shift, "mut")] = (ii, at)
            views[(li, shift, "wt")] = (ii, wtv)
            views[(li, shift, "delta")] = (ii, at - wtv)
            # neighbourhood means: the cache's own encoder X uses +/-4 windows, so the remaining six chunks are
            # plausibly the same three views averaged over a local window
            for k in (1, 2, 4, 8):
                acc, accw = [], []
                for i in ii:
                    lo, hi = max(0, posv[i] + shift - k), min(L, posv[i] + shift + k + 1)
                    acc.append(M[i, lo:hi, :].mean(0))
                    accw.append(W[lo:hi, :].mean(0))
                nbhd = torch.stack(acc).float()
                nbw = torch.stack(accw).float()
                views[(li, shift, f"nbhd{k}_mut")] = (ii, nbhd)
                views[(li, shift, f"nbhd{k}_wt")] = (ii, nbw)
                views[(li, shift, f"nbhd{k}_delta")] = (ii, nbhd - nbw)
    print("views", len(views), flush=True)

    print("\nchunk  view        layer shift  cos", flush=True)
    for c in range(K):
        best = (-1, None)
        for (li, shift, name), (ii, arr) in views.items():
            b = chunks[ii, c, :]
            a = arr - arr.mean(0, keepdim=True)
            b = b - b.mean(0, keepdim=True)
            cos = float(((a * b).sum(1) / (a.norm(dim=1) * b.norm(dim=1)).clamp_min(1e-9)).mean())
            if cos > best[0]:
                best = (cos, (name, li, shift))
        name, li, shift = best[1]
        print(f"  {c}    {name:8s} {li:6d} {shift:5d}  {best[0]:.4f}", flush=True)
    print("IDENT_DONE", flush=True)


if __name__ == "__main__":
    main()

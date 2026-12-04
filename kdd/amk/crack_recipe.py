"""Match the cached 1152-dim chunks against ESM-C 600M layer activations.

The reference sequences are recovered and the indexing is settled (target_seq[pos-1] is the wild-type residue, agreeing on
744 of 744 positions). What remains is which quantity produces each of the nine 1152-dim chunks in the stored block.

This embeds the wild-type sequence with the 600M checkpoint, keeps every layer's hidden state, and correlates each layer ---
at the mutated position and at whole-sequence means --- against each of the nine stored chunks. A high correlation against a
specific layer names the recipe; no correlation at all would mean the cache was built by something other than a plain
forward pass over this sequence.
"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
CACHE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
SEQ = R / "wt_fasta" / "target_seq.json"
M600 = Path("/inspire/hdd/project/scientific-evidence-protocol/tangkezheng-253108540239/biohub_esmc_600m")
ASSAY = sys.argv[1] if len(sys.argv) > 1 else "MAFG_MOUSE_Tsuboyama_2023_1K1V"
AA = "ACDEFGHIKLMNPQRSTVWY"


def main():
    seqs = json.loads(SEQ.read_text())
    seq = seqs[ASSAY]
    print(f"{ASSAY}: {len(seq)} residues", flush=True)
    blocks = sorted(CACHE.joinpath(ASSAY).glob("block_*.pt"))
    stored = torch.cat([torch.load(b, map_location="cpu", weights_only=False) for b in blocks], 0).float()
    n, D = stored.shape
    print("stored", tuple(stored.shape), flush=True)
    side = torch.load(SIDE / f"{ASSAY}.pt", map_location="cpu", weights_only=False)
    muts = [str(m) for m in side["mutants"]]
    if len(muts) != n:
        print(f"WARNING mutants {len(muts)} vs rows {n}; using the first {min(n, len(muts))}", flush=True)
    n = min(n, len(muts))

    cfg = json.loads((M600 / "config.json").read_text())
    print("config keys with layer/hidden:", {k: v for k, v in cfg.items()
                                             if "layer" in k or "hidden" in k or "d_model" in k}, flush=True)
    from transformers import AutoModelForMaskedLM, AutoTokenizer
    # the biohub checkpoint ships a remote-code shim that needs the esm package; transformers has a native ESMC port,
    # so load without trust_remote_code and fall back to installing esm only if that fails
    try:
        model = AutoModelForMaskedLM.from_pretrained(str(M600)).eval()
        tok = AutoTokenizer.from_pretrained(str(M600))
    except Exception as e:
        print("native port failed:", type(e).__name__, str(e)[:90], flush=True)
        import subprocess
        subprocess.run(["pip", "install", "-q", "esm"], check=False)
        model = AutoModelForMaskedLM.from_pretrained(str(M600), trust_remote_code=True).eval()
        tok = AutoTokenizer.from_pretrained(str(M600), trust_remote_code=True)
    try:
        model = model.to("cuda")
        dev = "cuda"
    except Exception:
        dev = "cpu"
    n_layers = getattr(model.config, "num_hidden_layers", None) or getattr(model.config, "n_layers", None)
    d_model = getattr(model.config, "hidden_size", None) or getattr(model.config, "d_model", None)
    print(f"model: {n_layers} layers, d_model {d_model}, device {dev}", flush=True)

    ids = tok(seq, return_tensors="pt").to(dev)
    with torch.no_grad():
        out = model(**ids, output_hidden_states=True)
    hs = out.hidden_states
    print("hidden states:", len(hs), "x", tuple(hs[0].shape), flush=True)
    # ESM-C usually prepends a BOS token: find the offset that makes residue 1 line up
    L = hs[0].shape[1]
    print("token length", L, "vs sequence", len(seq), "-> offset", L - len(seq), flush=True)
    off = L - len(seq)

    # positions of the first few variants (1-based mutant strings)
    pos = []
    for m in muts[:n]:
        try:
            pos.append(int(m[1:-1]) + off - 1)
        except Exception:
            pos.append(None)
    k = 9 if D % 9 == 0 else None
    if k is None:
        print("stored dim not divisible by 9"); return
    d = D // k
    print(f"stored has {k} chunks of {d}", flush=True)
    stored_chunks = stored[:n].view(n, k, d)

    # correlate each layer at the mutated position against each stored chunk
    idx = [i for i, p in enumerate(pos) if p is not None and 0 <= p < L]
    if len(idx) < 50:
        print("too few usable positions"); return
    idx = idx[:400]
    res = []
    for li, h in enumerate(hs):
        if h.shape[-1] != d:
            continue
        at = h[0, [pos[i] for i in idx], :].float().cpu()
        for c in range(k):
            sc = stored_chunks[idx, c, :]
            # column-wise correlation, averaged
            a = at - at.mean(0, keepdim=True)
            b = sc - sc.mean(0, keepdim=True)
            den = (a.norm(dim=1) * b.norm(dim=1)).clamp_min(1e-9)
            res.append((float((a * b).sum(1) / den).__class__ and float(((a * b).sum(1) / den).mean()),
                        li, c))
    res.sort(reverse=True)
    print("\nbest (mean cosine, layer, chunk):", flush=True)
    for r in res[:12]:
        print(f"  cos {r[0]:.4f}  layer {r[1]:3d}  chunk {r[2]}", flush=True)


if __name__ == "__main__":
    main()

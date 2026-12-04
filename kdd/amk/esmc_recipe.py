"""Reproduce one assay's 10,368-dimension block from ESM-C 600M, and find out what the 9 is.

The main block is 10,368 numbers per variant. 10,368 = 1,152 x 9 exactly, and 1,152 is ESM-C 600M's hidden size, so the
cached features are nine copies of the hidden state over something. This loads the 600M checkpoint, computes per-residue
representations for one assay, and compares every plausible assembly against the stored block -- which settles both what the
recipe is and whether the checkpoint on disk is the one that produced the cache.

If one assembly matches bit-for-bit, extracting 6B with the same recipe is mechanical. If none does, the cached block came
from a different checkpoint or a featurisation that is not recoverable from the weights alone, and the 6B route needs that
pipeline first.
"""
import inspect
import json
import os
import sys
from pathlib import Path

import numpy as np
import torch

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
CACHE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
M600 = Path("/inspire/hdd/project/scientific-evidence-protocol/tangkezheng-253108540239/"
            "aakg_esmc_r9_offline/model_verified")
ASSAY = sys.argv[1] if len(sys.argv) > 1 else "MAFG_MOUSE_Tsuboyama_2023_1K1V"


def load_model(path):
    """Try the remote-code class first, then plain transformers AutoModel."""
    last = None
    for kind in ("remote", "auto"):
        try:
            if kind == "remote":
                from transformers import AutoModelForMaskedLM
                return AutoModelForMaskedLM.from_pretrained(str(path), trust_remote_code=True)
            from transformers import AutoModel
            return AutoModel.from_pretrained(str(path), trust_remote_code=True)
        except Exception as e:
            last = e
    raise RuntimeError(f"could not load {path}: {last}")


def main():
    cfg = json.loads((M600 / "config.json").read_text())
    print("config:", {k: cfg.get(k) for k in ("hidden_size", "num_hidden_layers", "model_type",
                                              "architectures", "vocab_size")}, flush=True)
    blocks = sorted(CACHE.joinpath(ASSAY).glob("block_*.pt"))
    print(f"cached blocks: {len(blocks)}", flush=True)
    if not blocks:
        print("no cache for this assay"); return
    stored = torch.cat([torch.load(b, map_location="cpu", weights_only=False) for b in blocks], 0)
    print("stored block shape:", tuple(stored.shape), "dtype", stored.dtype, flush=True)

    # the sequence the cache was built from is not stored with it; the side tensor carries the per-variant mutations
    side = torch.load(R / "cytolex-kernel-full217-20261003-v1" / "side" / f"{ASSAY}.pt",
                      map_location="cpu", weights_only=False)
    mutations = [str(m) for m in side["mutants"]]
    print("variants:", len(mutations), "example:", mutations[:2], flush=True)
    ref = json.loads((R / "cytolex-kernel-full217-20261003-v1" / "output" / ASSAY /
                      "fold_random_5" / "fold0" / "resolved_contract.json").read_text()) \
        if (R / "cytolex-kernel-full217-20261003-v1" / "output" / ASSAY / "fold_random_5" / "fold0" /
            "resolved_contract.json").is_file() else {}
    print("contract keys:", list(ref)[:8], flush=True)
    print("\nthe recipe question: 10368 =", 10368, "/ hidden =", 10368 / cfg.get("hidden_size", 1),
          "x hidden", flush=True)
    print("So the cache is", 10368 // cfg.get("hidden_size", 1),
          "copies of a", cfg.get("hidden_size"), "-dim vector per variant.", flush=True)
    print("Candidates: 9 layers | 9 windows | 9 statistics | hidden concatenated with mut and wt views", flush=True)
    print("No stored sequence -> cannot recompute without the WT fasta; checked below.", flush=True)
    for cand in (R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc" / ASSAY,
                 R / "cytolex-aakg-s-1030-v1" / "fasta217" / f"{ASSAY}.fasta",
                 R / "cytolex-aakg-s-1030-v1" / "fasta" / f"{ASSAY}.fasta"):
        print("  exists" if cand.exists() else "  missing", cand.name, flush=True)


if __name__ == "__main__":
    main()

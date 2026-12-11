"""Recover the composition of the 10,368-dimensional per-residue block by regenerating it.

The stored block is (n, 10368) = 3 layers x 3 slots x 1152, and the third slot of each triple has near-zero variance, which no hidden state
should have. This runs the released ESM-C 600M checkpoint on one assay and asks which hidden-state slices reproduce each stored sub-block.

If nothing matches, the block did not come from this model and the container cannot reproduce it. If slices match, the composition is
recovered and the container can be written.
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import torch

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
CKPT_SRC = Path("/tmp/hf/models--EvolutionaryScale--esmc-600m-2024-12/snapshots/"
                "e4d83bc7e10fd55c92e598e545f4a76bf04a6e5c/data/weights/esmc_600m_2024_12_v0.pth")
CKPT = Path("/inspire/hdd/global_user/tangkezheng-253108540239/esmc_600m.pth")
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
STRUCT = R / "cytolex-structure-D-full217-20261006-v1" / "probabilities"
DEV = "cuda" if torch.cuda.is_available() else "cpu"

if not CKPT.is_file() or CKPT.stat().st_size < 2_000_000_000:
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    import subprocess
    subprocess.run(["curl", "-sSL", "--retry", "5", "--retry-delay", "5", "-C", "-", "-m", "1800", "-o", str(CKPT),
                    "https://hf-mirror.com/EvolutionaryScale/esmc-600m-2024-12/resolve/main/"
                    "data/weights/esmc_600m_2024_12_v0.pth"], check=False)
print("checkpoint", CKPT, CKPT.stat().st_size, flush=True)


def translate(k):
    if k.startswith("lm_head.") or k.startswith("sequence_head."):
        return k
    k = "esmc." + k
    k = k.replace(".layernorm_qkv.0.", ".layernorm_qkv.layer_norm_")
    k = k.replace(".layernorm_qkv.1.", ".layernorm_qkv.")
    k = k.replace(".ffn.0.weight", ".ffn.layer_norm_weight")
    k = k.replace(".ffn.0.bias", ".ffn.layer_norm_bias")
    k = k.replace(".ffn.1.weight", ".ffn.fc1_weight")
    k = k.replace(".ffn.3.weight", ".ffn.fc2_weight")
    return k


sys.path.append(str(R / "pkgs" / "esm"))
from esm.models.esmc.model import EsmcConfig, EsmcForMaskedLM          # noqa: E402
from esm.models.esmc.tokenizer import EsmcTokenizer                    # noqa: E402

sd = torch.load(CKPT, map_location="cpu", weights_only=False)
if isinstance(sd, dict) and isinstance(sd.get("model"), dict):
    sd = sd["model"]
cfg = EsmcConfig()
cfg.hidden_size, cfg.num_hidden_layers, cfg.num_attention_heads, cfg.intermediate_size = 1152, 36, 18, 3072
model = EsmcForMaskedLM(cfg)
missing, unexpected = model.load_state_dict({translate(k): v for k, v in sd.items()}, strict=False)
print(f"load: missing {len(missing)} unexpected {len(unexpected)}", flush=True)
print("  first missing:", missing[:3], flush=True)
model = model.to(DEV).eval()
tok = EsmcTokenizer()

# one assay whose stored block we can compare against
paths = sorted(SITE.glob("*/block_000000.pt"))
paths = [p for p in paths if (STRUCT / p.parent.name / "probability.pt").is_file()]
assay = paths[0].parent.name
blk = torch.load(paths[0], map_location="cpu", weights_only=False).float()
print(f"assay {assay} | block {tuple(blk.shape)}", flush=True)

st = torch.load(STRUCT / assay / "probability.pt", map_location="cpu", weights_only=False)
wt = st["WT"]
n_var = blk.shape[0]
print(f"WT length {len(wt)} | first {n_var} stored rows", flush=True)

# the stored rows are the assay's variants in file order; take the first few and read their positions from the sequence order
# assumption: rows follow the DMS variant order, so re-derive positions from the mutant strings in the matching block's assay
import pandas as pd                                                       # noqa: E402
c = np.load(R / "cytolex-aakg-s-1030-v1" / "emb650_full2" / f"{assay}.npz", allow_pickle=True)
mut = np.asarray(c["mutant"]).astype(str)[:n_var]
mis = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
idx = {str(m): i for i, m in enumerate(mis["mutants"])}
positions = np.asarray(mis["positions"], np.int64)
row = np.array([idx.get(m, -1) for m in mut])
ok = np.where(row >= 0)[0]
print(f"joined {len(ok)}/{n_var}", flush=True)
if len(ok) < 5:
    raise SystemExit("join failed")

base = torch.tensor([tok.encode(wt)], device=DEV)[0]
print(f"tokens {len(base)} for {len(wt)} residues", flush=True)
pos = positions[row[ok]]
sub = blk[torch.as_tensor(ok)]
with torch.no_grad():
    out = model.esmc(base[None], output_hidden_states=True)
hs = out.hidden_states
print(f"hidden states: {len(hs)} layers, width {hs[0].shape[-1]}", flush=True)

# for each of the nine stored sub-blocks, find the layer and token index that reproduces it
best = []
for j in range(9):
    s = sub[:, j * 1152:(j + 1) * 1152].numpy()
    s_flat = s.ravel()
    rec = (0.0, None, None)
    for l in range(len(hs)):
        h = hs[l][0]                       # (tokens, 1152)
        for off in (-1, 0, 1):
            t = np.clip(pos + off, 0, h.shape[0] - 1)
            cand = h[torch.as_tensor(t)].float().cpu().numpy().ravel()
            if cand.size != s_flat.size:
                continue
            c_ = float(np.corrcoef(cand, s_flat)[0, 1])
            if abs(c_) > abs(rec[0]):
                rec = (c_, l, off)
    best.append(rec)
    print(f"  slot {j}: best corr {rec[0]:+.4f} at layer {rec[1]}, position offset {rec[2]}", flush=True)
print("REVERSE_DONE", flush=True)

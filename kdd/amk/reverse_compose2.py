"""Recover the composition of the 10,368-dimensional block, bypassing the package's optional imports.

`esm.models.esmc.__init__` pulls `compatibility`, which pulls the SDK, which pulls structure utilities and biotite and brotli --- none of
which the transformer needs. Stubbing the two modules lets the model class import against torch and transformers alone.
"""
import importlib.util
import sys
import types
from pathlib import Path

import numpy as np
import torch

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
CKPT = Path("/inspire/hdd/global_user/tangkezheng-253108540239/esmc_600m.pth")
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
STRUCT = R / "cytolex-structure-D-full217-20261006-v1" / "probabilities"
DEV = "cuda" if torch.cuda.is_available() else "cpu"
sys.path.insert(0, str(R / "pkgs"))

# bypass the SDK: the model needs torch and transformers, not structure tooling
for name in ("esm.sdk", "esm.sdk.api", "esm.models.esmc.compatibility"):
    sys.modules[name] = types.ModuleType(name)
_load = lambda name, path: (lambda s: (s.loader.exec_module(_m), setattr(sys.modules, name, _m)))(
    importlib.util.spec_from_file_location(name, path))[0]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# compatibility is stubbed, so point the package at the real model module directly
esmc_pkg = types.ModuleType("esm.models.esmc")
esmc_pkg.__path__ = [str(R / "pkgs" / "esm" / "models" / "esmc")]
sys.modules["esm.models.esmc"] = esmc_pkg
model_mod = load_module("esm.models.esmc.model", R / "pkgs" / "esm" / "models" / "esmc" / "model.py")
EsmcConfig, EsmcForMaskedLM = model_mod.EsmcConfig, model_mod.EsmcForMaskedLM
print("model module loaded", flush=True)


def translate(k):
    if k.startswith("lm_head."):
        return k
    k = "esmc." + k
    k = k.replace(".layernorm_qkv.0.", ".layernorm_qkv.layer_norm_")
    k = k.replace(".layernorm_qkv.1.", ".layernorm_qkv.")
    k = k.replace(".ffn.0.weight", ".ffn.layer_norm_weight")
    k = k.replace(".ffn.0.bias", ".ffn.layer_norm_bias")
    k = k.replace(".ffn.1.weight", ".ffn.fc1_weight")
    k = k.replace(".ffn.3.weight", ".ffn.fc2_weight")
    return k


sd = torch.load(CKPT, map_location="cpu", weights_only=False, mmap=True)
if isinstance(sd, dict) and isinstance(sd.get("model"), dict):
    sd = sd["model"]
print(f"state dict keys {len(sd)} | first {list(sd)[:2]}", flush=True)
cfg = EsmcConfig()
cfg.hidden_size, cfg.num_hidden_layers, cfg.num_attention_heads, cfg.intermediate_size = 1152, 36, 18, 3072
model = EsmcForMaskedLM(cfg)
missing, unexpected = model.load_state_dict({translate(k): v for k, v in sd.items()}, strict=False)
print(f"load: missing {len(missing)}, unexpected {len(unexpected)}", flush=True)
print("  missing[:4]   ", missing[:4], flush=True)
print("  unexpected[:4]", unexpected[:4], flush=True)
if len(missing) > 40:
    raise SystemExit("too many parameters unassigned; the name mapping is wrong")
model = model.to(DEV).eval()

alph = "ACDEFGHIKLMNPQRSTVWY"
tok_index = {c: i for i, c in enumerate(alph)}
paths = [p for p in sorted(SITE.glob("*/block_000000.pt")) if (STRUCT / p.parent.name / "probability.pt").is_file()]
assay = paths[0].parent.name
blk = torch.load(paths[0], map_location="cpu", weights_only=False).float()
print(f"assay {assay} | block {tuple(blk.shape)}", flush=True)
wt = torch.load(STRUCT / assay / "probability.pt", map_location="cpu", weights_only=False)["WT"]
n_var = blk.shape[0]
mis = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
idx = {str(m): i for i, m in enumerate(mis["mutants"])}
positions = np.asarray(mis["positions"], np.int64)
mut = np.asarray(mis["mutants"]).astype(str)[:n_var]
row = np.array([idx.get(m, -1) for m in mut])
ok = np.where(row >= 0)[0][:64]
print(f"joined {len(ok)}/{n_var} | WT length {len(wt)}", flush=True)
if len(ok) < 5:
    raise SystemExit("join failed")

# every stored row is the same wild-type sequence, so one forward pass gives every hidden state
tokens = [1] + [tok_index.get(c, 0) + 4 for c in wt] + [2]
ids = torch.tensor([tokens], device=DEV)
with torch.no_grad():
    out = model.esmc(ids, output_hidden_states=True)
hs = out.hidden_states
print(f"hidden states {len(hs)} x {tuple(hs[0].shape)}", flush=True)

pos = positions[row[ok]]
sub = blk[torch.as_tensor(ok)]
best = []
for j in range(9):
    s = sub[:, j * 1152:(j + 1) * 1152].numpy()
    rec = (0.0, None, None)
    for l in range(len(hs)):
        h = hs[l][0]
        for off in (0, 1, -1):
            t = np.clip(pos + off, 0, h.shape[0] - 1)
            cand = h[torch.as_tensor(t)].float().cpu().numpy()
            if cand.size != s.size:
                continue
            c_ = float(np.corrcoef(cand.ravel(), s.ravel())[0, 1])
            if abs(c_) > abs(rec[0]):
                rec = (c_, l, off)
    best.append(rec)
    print(f"  slot {j}: corr {rec[0]:+.4f} layer {rec[1]} offset {rec[2]}", flush=True)
print("REVERSE_DONE", flush=True)

"""Is the 0.45 correlation between the stored block and a hidden state real, or is it what any hidden state gives?

The previous run found every sub-block correlating about 0.45 with layers 20 to 22 at offset +1. Hidden states at adjacent layers are nearly
identical to each other, so a value that high could be a generic similarity rather than a reconstruction. This compares it against three
controls: a random vector, the same hidden states with the position assignment permuted, and the mean hidden state of the whole sequence.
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
for name in ("esm.sdk", "esm.sdk.api", "esm.models.esmc.compatibility"):
    sys.modules[name] = types.ModuleType(name)


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


pkg = types.ModuleType("esm.models.esmc")
pkg.__path__ = [str(R / "pkgs" / "esm" / "models" / "esmc")]
sys.modules["esm.models.esmc"] = pkg
mm = load_module("esm.models.esmc.model", R / "pkgs" / "esm" / "models" / "esmc" / "model.py")

sd = torch.load(CKPT, map_location="cpu", weights_only=False, mmap=True)
if "model" in sd and isinstance(sd["model"], dict):
    sd = sd["model"]
cfg = mm.EsmcConfig()
cfg.hidden_size, cfg.num_hidden_layers, cfg.num_attention_heads, cfg.intermediate_size = 1152, 36, 18, 3072
model = mm.EsmcForMaskedLM(cfg)
ren = {}
for k, v in sd.items():
    k = k.replace("sequence_head.", "lm_head.")
    if not k.startswith(("lm_head.", "esmc.")):
        k = "esmc." + k
    k = k.replace(".layernorm_qkv.0.", ".layernorm_qkv.layer_norm_").replace(".layernorm_qkv.1.", ".layernorm_qkv.")
    k = k.replace(".ffn.0.weight", ".ffn.layer_norm_weight").replace(".ffn.0.bias", ".ffn.layer_norm_bias")
    k = k.replace(".ffn.1.weight", ".ffn.fc1_weight").replace(".ffn.3.weight", ".ffn.fc2_weight")
    ren[k] = v
miss, unexp = model.load_state_dict(ren, strict=False)
print(f"load: missing {len(miss)} unexpected {len(unexp)} | {miss[:2]}", flush=True)
model = model.to(DEV).eval()

alph = "ACDEFGHIKLMNPQRSTVWY"
ti = {c: i for i, c in enumerate(alph)}
assay = "A0A192B1T2_9HIV1_Haddox_2018"
blk = torch.load(SITE / assay / "block_000000.pt", map_location="cpu", weights_only=False).float()
wt = torch.load(STRUCT / assay / "probability.pt", map_location="cpu", weights_only=False)["WT"]
mis = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
idx = {str(m): i for i, m in enumerate(mis["mutants"])}
pos_all = np.asarray(mis["positions"], np.int64)
mut = np.asarray(mis["mutants"]).astype(str)[:blk.shape[0]]
row = np.array([idx.get(m, -1) for m in mut])
ok = np.where(row >= 0)[0]
pos = pos_all[row[ok]]
sub = blk[torch.as_tensor(ok)]

ids = torch.tensor([[1] + [ti.get(c, 0) + 4 for c in wt] + [2]], device=DEV)
with torch.no_grad():
    hs = model.esmc(ids, output_hidden_states=True).hidden_states

target = sub[:, 0:1152].numpy()
tsz = target.size
rng = np.random.default_rng(0)


def corr(a):
    return float(np.corrcoef(a.ravel(), target.ravel())[0, 1])


print(f"\ntarget dtype/shape {target.shape} | std {target.std():.4f} | mean {target.mean():+.4f}", flush=True)
print(f"random vector            {corr(rng.standard_normal(target.shape).astype(np.float32)):+.4f}", flush=True)
for l in (18, 20, 21, 22, 24, 30, 36):
    h = hs[l][0].float().cpu().numpy()
    real = corr(h[torch.as_tensor(np.clip(pos + 1, 0, h.shape[0] - 1))])
    perm = corr(h[torch.as_tensor(rng.permutation(np.clip(pos + 1, 0, h.shape[0] - 1)))] )
    mean_h = corr(np.broadcast_to(h.mean(0), target.shape))
    print(f"layer {l:2d}: real {real:+.4f} | permuted positions {perm:+.4f} | sequence mean {mean_h:+.4f}", flush=True)
print("RECOVER_TEST_DONE", flush=True)

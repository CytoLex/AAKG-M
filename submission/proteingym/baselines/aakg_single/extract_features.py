"""Compute the per-residue ESM-C features inside the container, replacing the 48 GB cache.

Transcribed from the extraction used for the paper (`extract_esmc.py` in the project tree), which reads a wild-type sequence,
mutates one token per variant, runs the frozen ESM-C 300M backbone and takes the hidden state at the mutated token position from
layers 15, 25 and 30. That produces a (3, 960) block per variant.

**Known gap, stated rather than papered over.** The method consumes 10,368-dimensional per-residue features, and the block this
function produces is 2,880. A further assembly step — which layers or positions are concatenated, and how `K = 4` contexts enter —
exists in the pipeline that generated the cache and has not been located. **Until it is, this file computes a block the method was
not trained with**, and the number it supports is unverified.

Usage:
    python3 extract_features.py --wt_sequence <protein> --mutants <csv of mutant strings> --out <npz>
"""
import argparse

import numpy as np
import torch

LAYERS = [15, 25, 30]
BATCH = 128
HIDDEN = 960
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


def build_backbone(weights_path):
    """The released ESM-C 300M checkpoint, with the key translation the original script needed."""
    from esm.models.esmc.model import EsmcConfig, EsmcForMaskedLM
    from esm.models.esmc.tokenizer import EsmcTokenizer

    sd = torch.load(weights_path, map_location="cpu", weights_only=False)
    if isinstance(sd, dict) and isinstance(sd.get("model"), dict):
        sd = sd["model"]
    cfg = EsmcConfig()
    cfg.hidden_size = HIDDEN
    cfg.num_hidden_layers = 30
    cfg.num_attention_heads = 15
    cfg.intermediate_size = 2560
    model = EsmcForMaskedLM(cfg)
    model.load_state_dict({translate(k): v for k, v in sd.items()}, strict=False)
    return model.to(DEVICE).eval(), EsmcTokenizer()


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


def extract(model, tok, wt_sequence, mutants):
    base = torch.tensor([tok.encode(wt_sequence)], device=DEVICE)[0]
    if len(base) != len(wt_sequence) + 2:
        raise ValueError(f"{len(wt_sequence)} residues but {len(base)} tokens")
    out_blocks = []
    with torch.no_grad():
        for s0 in range(0, len(mutants), BATCH):
            chunk = mutants[s0:s0 + BATCH]
            toks = base.repeat(len(chunk), 1)
            pos = []
            for r, m in enumerate(chunk):
                p = int(str(m)[1:-1])
                pos.append(p)
                toks[r, p] = tok.encode(str(m)[-1])[1]
            hs = model.esmc(toks, output_hidden_states=True).hidden_states
            idx = torch.arange(len(chunk), device=DEVICE)
            pv = torch.tensor(pos, device=DEVICE)
            out_blocks.append(torch.stack([hs[l][idx, pv] for l in LAYERS], dim=1).half().cpu().numpy())
    return np.concatenate(out_blocks, 0)  # (n, 3, 960)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", required=True)
    ap.add_argument("--wt_sequence", required=True)
    ap.add_argument("--mutants", required=True, help="csv with a `mutant` column, e.g. A123G")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import pandas as pd

    mutants = pd.read_csv(a.mutants)["mutant"].astype(str).tolist()
    model, tok = build_backbone(a.weights)
    feats = extract(model, tok, a.wt_sequence, mutants)
    np.savez_compressed(a.out, mutant=np.array(mutants), emb=feats)
    print(f"wrote {feats.shape} to {a.out}", flush=True)


if __name__ == "__main__":
    main()

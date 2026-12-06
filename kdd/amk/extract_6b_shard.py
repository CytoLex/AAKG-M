"""Extract ESM-C 6B features for a range of assays, following the recovered recipe.

The recipe, recovered by identification: the final hidden layer, at the mutated position with shift -1, read as wild-type,
mutant and difference, each also averaged over a +/-8 window. Eight of nine blocks in the 600M cache resolve to those views;
the ninth is filled with the windowed difference, which is what chunks 1 and 2 turned out to be.

Measured throughput on one assay: 762 variants in 87 seconds, about 8.7 per second, so the whole panel is roughly 20 hours
single-threaded and about 2.5 hours across eight shards.

Usage: python3 extract_6b_shard.py <offset> <count> <out_dir>
"""
import json
import os
import sys
from pathlib import Path

import torch

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
SEQ = R / "wt_fasta" / "target_seq.json"
MODEL = "/inspire/hdd/project/scientific-evidence-protocol/tangkezheng-253108540239/biohub_esmc_6b"
LAYER, SHIFT, WINDOW = -1, -1, 8


def main():
    off = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    cnt = int(sys.argv[2]) if len(sys.argv) > 2 else 10 ** 6
    out = Path(sys.argv[3] if len(sys.argv) > 3 else str(R / "feat6b"))
    out.mkdir(parents=True, exist_ok=True)

    seqs = json.loads(SEQ.read_text())
    only = os.environ.get("AAKG_ONLY")           # comma-separated assay names, for filling gaps
    assays = [p.stem for p in sorted(SITE.glob("*")) if (p / "features.pt").is_file()]
    pool = [a for a in assays if a in seqs]
    mine = [a for a in only.split(",") if a] if only else pool[off:off + cnt]
    print(f"shard {off}: {len(mine)} assays", flush=True)

    from esm.models.esmc import ESMC
    from esm.sdk.api import ESMProtein, LogitsConfig
    m = ESMC.from_pretrained(MODEL).eval()
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    m = m.to(dev)

    def emb(text):
        tok = m.encode(ESMProtein(sequence=text))
        with torch.no_grad():
            o = m.logits(tok, LogitsConfig(sequence=True, return_hidden_states=True))
        return o.hidden_states[LAYER][0].float().cpu()

    for ai, assay in enumerate(mine):
        try:
            path = out / f"{assay}.pt"
            if path.is_file():
                print(f"  {assay}: exists", flush=True); continue
            seq = seqs[assay]
            side = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
            muts = [str(x) for x in side["mutants"]]
            n = len(muts)
            wt = emb(seq)
            L, d = wt.shape
            o = L - len(seq)
            feats = torch.zeros(n, 9 * d, dtype=torch.float16)
            for i, mm in enumerate(muts):
                s = list(seq)
                for p in str(mm).split(":"):
                    try:
                        s[int(p[1:-1]) - 1] = p[-1]
                    except Exception:
                        pass
                mut = emb("".join(s))
                try:
                    pos = int(str(mm).split(":")[0][1:-1]) + o + SHIFT
                except Exception:
                    continue
                if not (0 <= pos < L):
                    continue
                lo, hi = max(0, pos - WINDOW), min(L, pos + WINDOW + 1)
                sm, sw = mut[pos], wt[pos]
                wm, ww = mut[lo:hi].mean(0), wt[lo:hi].mean(0)
                dl = wm - ww
                feats[i] = torch.cat([sw, sm, sm - sw, ww, wm, dl, dl, dl, dl]).to(torch.float16)
            torch.save(feats, path)
            print(f"  {ai+1}/{len(mine)} {assay}: {n} variants saved", flush=True)
        except Exception as e:
            print(f"  {assay}: {type(e).__name__} {str(e)[:70]}", flush=True)
    print("SHARD_DONE", flush=True)


if __name__ == "__main__":
    main()

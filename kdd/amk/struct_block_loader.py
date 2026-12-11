"""Load the ProteinMPNN structural block, the fourth block of the reported method.

The cache is one `probability.pt` per assay under `cytolex-structure-D-full217-.../probabilities/<assay>/`, produced by official
ProteinMPNN `conditional_probs(backbone_only=False)`, i.e. `p(a_i | X, WT_{-i})`, then per-repeat log-softmax over the canonical 20,
arithmetic mean across repeats, clamped at 1e-12, renormalised once, and stored as a natural log ("finalq" in the stored definition).

The feature for a mutation at position `i` from `a` to `b` is the **log-odds of that substitution under the structure**,
`logq[i, b] - logq[i, a]`, averaged over the ±4 sequence neighbourhood of `i` -- the local structural context of the position rather than
the single residue, which is how the reported block is defined.

The loader is defensive about the key name and the tensor orientation, because the file also carries a long metadata dict and the
tensor's name is not part of the cache contract.
"""
from pathlib import Path

import numpy as np
import torch

AA = "ACDEFGHIKLMNPQRSTVWY"
AAI = {c: i for i, c in enumerate(AA)}
STRUCT = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239") / \
    "cytolex-structure-D-full217-20261006-v1" / "probabilities"
NEIGH = 4


def _find_logq(obj):
    """Return the (n_residues, 20) tensor, whatever it is called and whichever way round it is stored."""
    cands = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if torch.is_tensor(v) and v.dim() == 2 and 20 in v.shape:
                cands.append((k, v))
    if not cands:
        return None, None
    # prefer a key that says what it is, otherwise take the largest such tensor
    cands.sort(key=lambda kv: (("logq" in kv[0].lower() or "log" in kv[0].lower()), kv[1].numel()), reverse=True)
    k, v = cands[0]
    if v.shape[1] != 20:
        v = v.T
    return k, v.float()


def load_struct(assay, positions, wt_aa, mut_aa):
    """(n_mutants, 1 + 2*NEIGH) log-odds of the substitution in its local structural context.

    `positions` are 0-based residue indices into the cached protein; `wt_aa` and `mut_aa` are single-letter codes. Returns None when
    the cache is missing or does not cover the position, so a caller can drop the block rather than the assay.
    """
    p = STRUCT / assay / "probability.pt"
    if not p.is_file():
        return None
    try:
        obj = torch.load(p, map_location="cpu", weights_only=False)
    except Exception:
        return None
    key, logq = _find_logq(obj)
    if logq is None:
        return None
    n = logq.shape[0]
    out = np.full((len(positions), 1 + 2 * NEIGH), np.nan, np.float32)
    for r, (pos, wa, wb) in enumerate(zip(positions, wt_aa, mut_aa)):
        i = int(pos)
        if i >= n or wa not in AAI or wb not in AAI:
            continue
        # the substitution's log-odds at its own position, then the same quantity over the sequence neighbourhood
        for off in range(-NEIGH, NEIGH + 1):
            j = i + off
            if 0 <= j < n:
                out[r, off + NEIGH] = float(logq[j, AAI[wb]] - logq[j, AAI[wa]])
    if not np.isfinite(out).any():
        return None
    # a residue at a protein edge has no neighbour on one side; the column mean is the neutral fill
    col = np.nanmean(np.where(np.isfinite(out), out, np.nan), axis=0)
    col = np.where(np.isfinite(col), col, 0.0)
    bad = ~np.isfinite(out)
    out[bad] = np.take(col, np.where(bad)[1])
    return torch.from_numpy(out)

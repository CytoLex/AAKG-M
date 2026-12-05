"""Why does the method lose on Activity and Binding, and does a global structural block help there?

The two categories carry 40% of the official score between them and the method is behind on both. Two questions:

  1  is the structural block worth less there than elsewhere? -- if so the deficit has a specific cause
  2  does a GLOBAL structural descriptor (whole-protein context rather than the +-4 local neighbourhood) recover it?

Activity and Binding effects are often not local: an active site, an interface, an allostery-relevant residue far from the
mutation. The current block describes only the immediate sequence neighbourhood.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from scipy.stats import spearmanr

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
STRUCT = R / "cytolex-structure-D-full217-20261006-v1" / "probabilities"
COMPACT = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
REUSE = R / "kdd_out" / "struct_reuse" / "donor_map.json"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
ARTEFACT = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239/kdd_out")
DEV = "cuda" if torch.cuda.is_available() else "cpu"
AA = "ACDEFGHIKLMNPQRSTVWY"
LAM = 0.3
reuse = __import__("json").loads(REUSE.read_text()) if REUSE.is_file() else {}
ref = pd.read_csv(REF).set_index("DMS_id")

# take the Activity and Binding assays that have structure, plus a matched sample of the others
tgt = ref[ref.coarse_selection_type.isin(["Activity", "Binding"])].index.tolist()
oth = ref[~ref.coarse_selection_type.isin(["Activity", "Binding"])].index.tolist()
assays = [a for a in tgt if (SITE / a / "features.pt").is_file()][:60]
print(f"assays: {len(assays)} ({sum(1 for a in assays if a in tgt)} targeted)", flush=True)


def std(tr, ev):
    c, s = tr.mean(0), tr.std(0, unbiased=False)
    ok = s > 0
    sd = torch.where(ok, s, torch.ones_like(s))
    return (torch.where(ok, (tr - c) / sd, torch.zeros_like(tr)),
            torch.where(ok, (ev - c) / sd, torch.zeros_like(ev)))


def gb(a, b=None):
    b = a if b is None else b
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / max(b.shape[1], 1))


def solve(sub, blk, tr, te, y):
    g = gq = None
    for n in sub:
        x, xv = std(blk[n][tr], blk[n][te])
        a, b = gb(x), gb(xv, x)
        g = a if g is None else g + a
        gq = b if gq is None else gq + b
    g, gq = g / len(sub), gq / len(sub)
    reg = g.clone()
    reg.diagonal().add_(LAM)
    try:
        al = torch.cholesky_solve(y[:, None].double(), torch.linalg.cholesky(reg.double())).ravel()
    except Exception:
        return None
    return (gq.double() @ al).cpu().numpy()


rows = []
for assay in assays:
    fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
    main = fp["features"].float().to(DEV)
    pos = np.asarray(fp["positions"], np.int64)
    sm = [str(m) for m in fp["mutants"]]
    idx = {m: i for i, m in enumerate(sm)}
    c = np.load(COMPACT / f"{assay}.npz", allow_pickle=True)
    mut = np.asarray(c["mutant"]).astype(str)
    y = np.asarray(c["DMS_score"], float)
    keep = np.array([i for i, m in enumerate(mut) if m in idx])
    if len(keep) < 100:
        continue
    mut, y = mut[keep], y[keep]
    row = np.array([idx[m] for m in mut])
    sraw = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
    si = {m: i for i, m in enumerate(np.asarray(sraw["mutants"]).astype(str))}
    srow = np.array([si.get(m, -1) for m in mut])
    ok = np.where(srow >= 0)[0]
    if len(ok) < 100:
        continue
    mut, y, row = mut[ok], y[ok], row[ok]
    blk = {"seq": main[torch.as_tensor(row)],
           "evo": sraw["side"].float().to(DEV)[torch.as_tensor(srow[ok])]}
    p = STRUCT / assay / "probability.pt"
    if not p.is_file() and assay in reuse:
        q = STRUCT / reuse[assay]["donor"] / "probability.pt"
        p = q if q.is_file() else p
    glob = None
    if p.is_file():
        st = torch.load(p, map_location="cpu", weights_only=False)
        q = torch.as_tensor(np.asarray(st["q"], np.float64)).float().to(DEV)
        logq = torch.log(q.clamp_min(1e-9))
        pi = pos[row]
        site = logq[torch.as_tensor(pi)]
        w = torch.as_tensor([AA.index(m[0]) for m in mut], device=DEV).long()
        m_ = torch.as_tensor([AA.index(m[-1]) for m in mut], device=DEV).long()
        llr = site.gather(1, m_[:, None]) - site.gather(1, w[:, None])
        nb = torch.zeros_like(site)
        for off in range(-4, 5):
            nb = nb + logq[(torch.as_tensor(pi) + off).clamp(0, logq.shape[0] - 1)]
        blk["struct"] = torch.cat([site, llr, nb / 9.0], 1)
        # GLOBAL structural context: whole-protein summary, identical for every variant of the assay
        # plus the full distance profile from the mutated site to every residue
        xyz = torch.as_tensor(np.asarray(st["xyz"], np.float64)).float().to(DEV)
        if xyz.shape[0] > int(pi.max()):
            d = (xyz[torch.as_tensor(pi)][:, None, :] - xyz[None, :, :]).norm(dim=2)
            order = torch.argsort(d, 1)
            nearest = d.gather(1, order[:, 1:9])
            prof = torch.cat([nearest, d.mean(1, keepdim=True), d.std(1, keepdim=True)], 1)
            blk["dist"] = prof
    fold = np.asarray(c["fold_random_5"], np.int64)[keep][ok]
    for ver in (["seq", "evo"], ["seq", "evo", "struct"], ["seq", "evo", "dist"],
                ["seq", "evo", "struct", "dist"]):
        if any(n not in blk for n in ver):
            continue
        rho = []
        for f in range(5):
            tr = np.where(fold != f)[0]
            te = np.where(fold == f)[0]
            if len(tr) < 20 or len(te) < 3:
                continue
            yy = y[tr]
            yz = torch.from_numpy((yy - yy.mean()) / (yy.std() + 1e-12)).to(DEV).float()
            pred = solve(ver, blk, torch.as_tensor(tr), torch.as_tensor(te), yz)
            if pred is None or len(np.unique(pred)) < 3:
                continue
            r = spearmanr(pred, y[te]).correlation
            if np.isfinite(r):
                rho.append(r)
        if rho:
            rows.append({"assay": assay, "cfg": "+".join(ver), "r": float(np.mean(rho))})
df = pd.DataFrame(rows)
for cfg, g in df.groupby("cfg"):
    per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
    print(f"\n  {cfg}", flush=True)
    for c_, h in per.groupby("coarse_selection_type"):
        sc = h.groupby("UniProt_ID")["v"].mean().mean()
        print(f"    {str(c_):20s} n={len(h):3d}  {sc:.6f}", flush=True)
print("DIAG_DONE", flush=True)

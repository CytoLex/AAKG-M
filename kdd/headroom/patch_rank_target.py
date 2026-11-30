"""Patch esm_ladder.py to train on rank-warped targets and export per-scheme predictions.

Spearman is invariant to monotone transforms of the target, so warping the target to within-assay percentile ranks
changes only the loss landscape, not the metric being optimised for. It is the cheapest way to ask whether the shipped
training procedure was optimising the wrong objective -- Section 3.6 of the paper says the metric matters, and this is
the training-side counterpart.

Usage: python3 patch_rank_target.py <source esm_ladder.py> <destination>
"""
import pathlib
import sys

src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
s = src.read_text()

s = s.replace(
    '    ap.add_argument("--rank-target", action="store_true")',
    '    ap.add_argument("--rank-target", action="store_true")\n    ap.add_argument("--dump", default="")',
)

old = "    yy = y.copy()"
assert old in s, "target normalisation block not found"
s = s.replace(old, '''    yy = y.copy()
    if a.rank_target:
        yy = np.zeros_like(y, dtype=np.float64)
        for _k in np.unique(assay):
            _m = assay == _k
            yy[_m] = pd.Series(y[_m]).rank(pct=True).to_numpy() - 0.5''')

s = s.replace("    units = []", '''    units = []
    flat_ids = None
    dump_rows = []
    if a.dump:
        _vv = []
        for f in sorted(EMB_SITE.glob("*.npz")):
            d = np.load(f, allow_pickle=True)
            ok = d["valid"].astype(bool) & np.isfinite(d["DMS_score"].astype(np.float32))
            if ok.sum() < 40 or f.stem not in set(assay):
                continue
            _vv.append(np.asarray(d["mutant"])[ok].astype(str))
        flat_ids = np.concatenate(_vv) if _vv else np.array([])''')

s = s.replace('        print(f"  {scheme} done", flush=True)',
'''        if flat_ids is not None and len(flat_ids) == len(pred):
            dump_rows.append(pd.DataFrame({"assay": assay, "variant_id": flat_ids,
                                           "scheme": scheme, "pred": pred}))
        print(f"  {scheme} done", flush=True)''')

s = s.replace("    u = pd.DataFrame(units)",
'''    if a.dump and dump_rows:
        pd.concat(dump_rows, ignore_index=True).to_csv(a.dump, index=False)
    u = pd.DataFrame(units)''')

dst.write_text(s)
print("patched", dst)

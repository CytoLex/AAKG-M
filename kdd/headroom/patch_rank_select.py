"""Patch esm_ladder.py so the reported model is chosen by held-out Spearman, not by a fixed epoch count.

What this fixes: the shipped expert was trained for a fixed 30 epochs per fold with no validation split, so nothing
about it was ever selected on the metric the paper reports. This adds an inner validation slice inside each training
fold, tracks Spearman on it every epoch, keeps the best state, and predicts the held-out fold with that state.

Also folds in the rank-warped target option and per-scheme prediction export, which the earlier sweep needed.

Usage: python3 patch_rank_select.py <esm_ladder.py> <destination>
"""
import pathlib
import sys

src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
s = src.read_text()

s = s.replace(
    '    ap.add_argument("--rank-target", action="store_true")',
    '    ap.add_argument("--rank-target", action="store_true")\n'
    '    ap.add_argument("--select", action="store_true")\n'
    '    ap.add_argument("--dump", default="")',
)

old_yy = "    yy = y.copy()"
assert old_yy in s, "target block not found"
s = s.replace(old_yy, '''    yy = y.copy()
    if a.rank_target:
        yy = np.zeros_like(y, dtype=np.float64)
        for _k in np.unique(assay):
            _m = assay == _k
            yy[_m] = pd.Series(y[_m]).rank(pct=True).to_numpy() - 0.5''')

# per-scheme export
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

# the training block: inner validation split, best-epoch tracking, restore
old_block = '''            rng = np.random.default_rng(a.seed * 100 + f)
            for ep in range(a.epochs):
                model.train()
                perm = rng.permutation(tr)
                for s0 in range(0, len(tr), 16384):
                    idx = perm[s0:s0 + 16384]
                    out = model(Xt[idx])
                    loss = ((out - yt[idx]) ** 2).mean()
                    if a.variant == "dist" and a.alpha > 0:
                        loss = (1 - a.alpha) * loss + a.alpha * ((out - tt[idx]) ** 2).mean()
                    opt.zero_grad()
                    loss.backward()
                    opt.step()
                sch.step()
            model.eval()'''
assert old_block in s, "training block not found"
new_block = '''            rng = np.random.default_rng(a.seed * 100 + f)
            if a.select:
                _p = np.random.default_rng(a.seed * 977 + f).permutation(tr)
                _n = max(2000, int(0.2 * len(tr)))
                val_idx, tr_fit = _p[:_n], _p[_n:]
            else:
                val_idx, tr_fit = None, tr
            best = (-2.0, None)
            for ep in range(a.epochs):
                model.train()
                perm = rng.permutation(tr_fit)
                for s0 in range(0, len(tr_fit), 16384):
                    idx = perm[s0:s0 + 16384]
                    out = model(Xt[idx])
                    loss = ((out - yt[idx]) ** 2).mean()
                    if a.variant == "dist" and a.alpha > 0:
                        loss = (1 - a.alpha) * loss + a.alpha * ((out - tt[idx]) ** 2).mean()
                    opt.zero_grad()
                    loss.backward()
                    opt.step()
                sch.step()
                if a.select and val_idx is not None:
                    model.eval()
                    with torch.no_grad():
                        pv = model(Xt[torch.from_numpy(val_idx).to(device)]).cpu().numpy()
                    rv = pd.Series(yy[val_idx]).corr(pd.Series(pv), method="spearman")
                    if np.isfinite(rv) and rv > best[0]:
                        best = (float(rv), {k: v.detach().clone() for k, v in model.state_dict().items()})
                    model.train()
            if a.select and best[1] is not None:
                model.load_state_dict(best[1])
            model.eval()'''
s = s.replace(old_block, new_block)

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

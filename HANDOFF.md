# Research handoff

Everything needed to continue this project without the person who built it.

---

## 1. What this is

A submission to the **IJCAI 2027 AI4Science special track**. Full paper due **2027-01-11**, notification **04-21**, camera-ready **05-24**,
all 23:59 AoE. **PPI payment USD 100 by 01-18.** **The special track has no rebuttal phase** — there is no second chance to answer a reviewer,
so every claim has to be defensible in the submitted text.

**Format is fixed and satisfied**: 9 pages total — 7 of body, up to 2 of references. The current build is **8 pages, 7 body, references starting
at the top of page 8**. Do not let the body grow.

---

## 2. Where everything lives

```
release/AAKG-M/            <- repo root for everything below
  kdd/
    ijcai_sections/          8 ACTIVE section files — the only prose that ships
    latex_ijcai/
      make_tex.py            assembles the sections; holds the abstract inside the PRE raw string
      build.sh               tectonic build
      paper.tex, paper.md    generated, do not edit
      AAKG_IJCAI_draft.pdf   the deliverable
    amk/                     106 experiment scripts (see §6)
    figures/make_figs_ijcai.py   both figures
    per_assay/final_method_vs_kermut.csv   the release artefact, 3249 rows at (assay, scheme, fold)
    *.md                     200 documents; the newest are the authoritative ones
  submission/                 Dockerfile, model card, container blockers
```

**The eight active sections**, in order: `IJ1_INTRO`, `IJ2_RELATED`, `IJ3_METHOD`, `IJ4A_LADDER`, `IJ4B_FAILURES`, `IJ5_UTILITY`, `IJ6_ETHICS`,
`IJ7_DISCUSSION`. **Thirteen more section files exist and are NOT read** — they are dead drafts. Editing them changes nothing.

**The 200 `.md` documents in `kdd/` are a working log, not documentation.** Most describe superseded results. **The four that are current**:

| file | what it holds |
|---|---|
| `FACTORED_VS_CONTROL_FINAL.md` | the five-setting factored-vs-control table |
| `ROTATION_FINAL.md` | the rotation attribution result |
| `MATCHED_CONTROL_RESULT.md` | the control that was broken and what it showed |
| `SITE_DECOMPOSITION_RESULT.md` | the between/within-position decomposition |

---

## 3. The method, in one paragraph

A closed-form kernel-ridge predictor. Five information blocks — `main` (ESM-C 600M per-residue, 10368 dims), `side` (1 LLR + 8 MSA), `struct`
(official ProteinMPNN conditional probabilities + LLR + ±4 neighbourhood), `site` (ESM-2 650M, 2 layers × 1280), `pool` (1280 mean-pooled). Per
assay-fold, a position-split inner CV picks a ridge λ and optionally a block subset; predictions from the top-5 configurations are averaged. On
top of that, a **factored substitution term** trained across proteins: $u(i,a\to b)=q(t_i)\odot(v_b-v_a)$, added to the kernel at a fixed weight.

---

## 4. The numbers, and which of them survive scrutiny

| claim | value | status |
|---|---:|---|
| reported method, 217 assays, official aggregation | **0.663235** | reproducible from the artefact |
| Kermut, identical folds | 0.657028 | reproducible |
| difference | **+0.006206** | **interval $[-0.005775,+0.014368]$ includes zero** |
| single configuration, no averaging | 0.655548 | below Kermut |
| independently rebuildable | 0.654535 | below Kermut |
| **configuration averaging's share** | **0.007687** | **larger than the entire lead** |

**The headline is an average of five separately fitted predictors and its gain is worth more than the lead itself.** Any rewrite must either keep
that disclosure or replace the object with a single predictor — and a single predictor was tried and is worse (`COMPLETE_SINGLE_MODEL_RESULT.md`:
kernel averaging loses $0.000475$ at full width, 88 of 217).

**The factorised component, the current centre of the paper, in full:**

| comparison | result | status |
|---|---:|---|
| factored vs base $K_0$, 182 assays | $+0.003351$ | point estimate; the paired version at $p=0.2566$ |
| **factored vs matched MLP, 5 settings** | **trades places** | 2 of 5 significant for factored |
| **rotation: factored loss vs MLP loss** | **$-0.009471$ vs $-0.006550$, $p=0.0202$** | **the one result specific to the factorisation** |
| rotation on a context-only projection | $+0.000813$, n.s. | the intervention does nothing to a representation with no cross-position structure |

**The defensible claim is a mechanism, not a score**: a matched nonlinear control reaches the same score by another route, and destroying
cross-position structure costs the factored term 45 % more while leaving the control-adjacent ordinary projection untouched.

---

## 5. Cluster access — read this before doing anything

```bash
ssh qz                                   # ONLY route that works; both the host and the job containers
inspire login --account tkz              # expires about every 6 hours; ask for a fresh login
```

**Every command needs `--account tkz`.** Jobs:

```bash
PYTHONPATH=remote_ablation/platform_patch inspire --account tkz --json job create \
  --name <name> --workspace "可上网GPU资源" \
  --project "基于科学证据协议的干湿协同自主科学发现平台" \
  --group "4090-2-cuda12.8" -q "1,10,100" \
  --image "ngc-pytorch:25.02-cuda12.8.0-py3" --nodes 1 --max-time 14 \
  --description "<what it does>" -c "<shell>"
```

**Data root** (`R` below):

```
/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239
```

| path under `R` | contents |
|---|---|
| `cytolex-kernel-full217-20261003-v1/features/esmc/<assay>/` | `features.pt` (mutants, positions, the 10368 block), `side/<assay>.pt` |
| `cytolex-structure-D-full217-20261006-v1/` | ProteinMPNN `probabilities/<assay>/probability.pt`; **`RESULTS/oof_predictions.csv` — Kermut's per-variant predictions and the targets** |
| `cytolex-aakg-s-1030-v1/emb650_site217/<assay>.npz` | `emb` (n, 2560) per-site ESM-2 |
| `cytolex-aakg-ablation-1103-v1/ref_slim.csv` | the 217-assay reference table: `UniProt_ID`, `coarse_selection_type` |
| `kdd_out/` | experiment outputs: `pred_*.csv` (per-variant predictions), `jointproj_*.csv`, `select_*.csv` |
| `full/ qd/ matchedmlp2/ rotain/ budget/` | the seven-arm 2×2 results per setting |
| `weights_esmc600/`, `/inspire/hdd/global_user/.../esmc_600m.pth` | ESM-C 600M checkpoint (2.3 GB, **on the HDD** — the flash fs has ~2 GB free) |

**Two operational traps that cost hours:**

1. **`/inspire/ssd` is a 10 TB filesystem with about 2 GB free.** Anything large goes to `/inspire/hdd/global_user/tangkezheng-253108540239/`.
2. **Shard offsets are script-specific.** `joint_proj.py` multiplies the offset by the shard count internally; the `amk_*` scripts do not.
   Passing the wrong one silently covers 29 assays instead of 217 without erroring.

---

## 6. The scripts that matter

| script | what it does |
|---|---|
| `amk/reproduce_selfcontained.py` | **rebuilds the headline from the committed csv.** Run this first. Prints 0.663235 vs 0.657028 |
| `amk/env_sub_2x2.py` | **the seven-arm 2×2**: `none`, `ordinary`, `mlp`, `envsub`, `envsub_rot`, `mlp_rot`, `ordinary_rot` × query / query+contrast. `AAKG_REPS` selects arms, `AAKG_BUDGET`/`AAKG_SITES` set the label and position budget |
| `amk/joint_proj.py` | adds a projection kernel to the base; `AAKG_SAVE_PRED=1` writes per-variant predictions; `AAKG_TRUNC` truncates the support set |
| `amk/proj_meta.py` | trains the projection **through the KRR solve** (gradients through Cholesky) |
| `amk/agg_2x2.py`, `agg_budget.py`, `agg_rot.py` | the three aggregators; **all compute official aggregation on the intersection and report the paired column** |
| `amk/site_decomp.py` | between/within-position decomposition from saved predictions |
| `amk/shortlist.py`, `kermut_budget.py` | fixed-budget shortlist, against random and against Kermut |
| `amk/reverse_compose2.py`, `recover_test.py` | the feature-recovery attempt and the control that falsified it |
| `figures/make_figs_ijcai.py` | both figures |

**Rebuild the paper:**

```bash
cd kdd/figures && python3 make_figs_ijcai.py
cd ../latex_ijcai && python3 make_tex.py && ./build.sh    # needs tectonic, e.g. /tmp/tectonic
```

**The build prints the page count and warns on overflow. That check is the only guard on the page limit.**

---

## 7. What is settled

**The method is saturated.** $0.663235$ with an interval spanning zero, and configuration averaging contributes more than the lead. **Do not spend
compute trying to raise it.**

**The cross-assay component is real and small.** $+0.001479$ with 130 of 201 at $p<0.0001$ after 12 epochs through the actual estimator — and the
3-epoch value was $76\%$ lower, so it was under-trained. **Its first principal component captures $87\%$ of the gain**, so it is largely a learned
scalar prior.

**The ensemble is necessary.** Averaging kernels and fitting once is worse.

**The container cannot reproduce the feature and this is proven, not assumed.** The ESM-C 600M checkpoint was obtained and **loads with zero
unassigned tensors**; searching all 37 layers at three offsets gives $0.44$–$0.51$ **that does not change when positions are permuted** and is
**higher against the sequence mean than against the real positions** — so the block is a learned transformation whose parameters are not in the
tree. See `FEATURE_DEFINITION_FINAL.md`.

**The within-position capability is real, at $0.4613$ against $0.7488$ between positions.** Spearman's null is zero. **It is weaker, not absent** —
an earlier version of the paper called this "chance" and that was wrong.

**The fixed-budget comparison is the strongest deployment result**: a ten-candidate shortlist is ahead of Kermut at $+0.0207$ ($p=0.0213$), and
ahead at 20 and 50 as well.

---

## 8. What is not done, in priority order

**1. The paper still claims more about the factorisation than the controls support.** §4 and the abstract say it is worth $+0.003351$ against the
base with an interval excluding zero. **Against the matched control no such interval exists.** The mechanism result in `ROTATION_FINAL.md` is what
should be in its place.

**2. Coverage is 207 of 217** on the prediction analyses and 65 on the rotation. The gap is documented and does not invert any sign, but **no
figure should be quoted as full-panel without saying so.**

**3. Nothing is on an equal footing across settings.** The arms in the 2×2 cover different assay counts; **only the paired column on the
intersection is safe to read.** Unifying this is a single run with a fixed evaluation window and is worth doing before any table is finalised.

**4. The title and abstract still promise a sample-complexity boundary** ("What a Few Hundred Labels Can and Cannot Buy") that the evidence does
not support — the label-budget curve is flat to positive in both directions and the largest measured gains are not at small budgets.

**5. The 2×2 was never run at the main panel's coverage.** It runs 40 assays per shard on a held-out window for cost reasons.

---

## 9. The failure modes this project keeps hitting — read before trusting any number

**Every one of these produced a plausible-looking number and no error.**

| failure | how it looked |
|---|---|
| aggregation order | row-level mean vs assay-level mean differ in the third decimal; the official metric averages **within an assay first** |
| shard offsets | a 16-shard run covered 29 assays because the offset was multiplied twice |
| caption-by-position | inserting a table shifted every later caption onto the wrong table |
| `try/except: continue` | a fallback swallowed its own exception; a successful export of 217 looked like a failure of 201 |
| summary counting the wrong thing | the export **was** complete; the log line counted the training set |
| `nn.Embedding` indexed not called | the matched control crashed on every run and was never noticed because its absence looked like "not yet run" |
| **conclusions written before the data** | twice: the abstract carried a single-model claim the full candidate set reversed, and I wrote "the factorisation is not the source" from two settings that the five-setting table contradicted |

**The rule that follows: never read a comparison across rows that were produced by different runs, and never write a claim until the run that
could reverse it has finished.**

---

## 10. First three things to do

1. **`python3 kdd/amk/reproduce_selfcontained.py`** — confirms the artefact and the headline in under a minute.
2. **Read `FACTORED_VS_CONTROL_FINAL.md` and `ROTATION_FINAL.md`** — they decide what the paper may claim about its central component.
3. **Rebuild the PDF and check the page count** — then decide whether to rewrite §4 around the mechanism result or to demote the factored term to
   a bordered finding.

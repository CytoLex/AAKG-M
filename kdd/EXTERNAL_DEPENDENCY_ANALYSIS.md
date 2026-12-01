# How much of this method is other people's models, and what to do about it

Written for an external reviewer asked to judge one question: **the method depends on external models at four separate
levels, one of them hidden. Which dependencies are acceptable, which have to be engineered away, and what is the
cheapest path to a version that stands on its own?**

All numbers are measured on the ProteinGym supervised substitution panel, 217 assays, 651 assay-by-scheme units, official
category-balanced aggregation. Compute and artifacts are described at the end.

## 1. The dependency inventory

Our own components are: **AMK** (assay-adaptive mixed structure kernel), **D** (additive-structure kernel), **X** (a
distilled representation encoder), and the gating machinery. The external component is **Kermut** (Groth et al., 2024),
a composite-kernel Gaussian process.

| # | artifact | what it does | depends on Kermut how |
|---|---|---|---|
| 1 | shipped fusion, **0.692** | `0.4·Kermut + 0.4·AMK + 0.2·X` | **as a prediction input**, 40% of the weight |
| 2 | expert **X** | distilled encoder | **as a teacher**, α = 0.9 toward `0.4·Kermut_z + 0.5·AMK_z` |
| 3 | single-backbone, **0.688** | `z(bb) + g(c)·(z(res) − z(bb))` | **as the backpack**, i.e. its predictions are the base |
| 4 | the **gate** `g(c)` | sigmoid over assay-context statistics | **as context features**: `K_std_z`, `K_mean_z`, `D_K_corr_z`, `K_A_corr_z` |

Level 4 is the one that hid. A variant that uses only AMK and D as prediction inputs is not dependency-free, because the
gate still consumes Kermut's per-assay mean, spread and cross-expert correlations. Those are unlabelled statistics, so
nothing leaks, but Kermut must still be run on the assay to compute them.

**So no artifact we have is free of Kermut, at any level.**

## 2. What the measurements say about breaking it

Two-experts-at-a-time, gated single model, AMK and D only in the prediction path:

| configuration | score |
|---|---:|
| Kermut alone (external) | 0.662540 |
| AMK alone (ours) | 0.662033 |
| D alone (ours) | 0.656215 |
| **0.5·D + 0.5·Kermut** (the script's `Blend` baseline) | 0.683193 |
| **Kermut backbone + AMK residual, gated** | **0.687974** |
| Kermut backbone + **D** residual, gated | 0.682849 |
| **AMK backbone + D residual, gated** | **0.662835** |
| AMK backbone + D residual, **linear** gate | 0.664536 |

Three facts fall out.

**(a) The structural expert that matters is AMK, not D.** With Kermut as backbone, an AMK residual reaches 0.68797 while
a D residual reaches 0.68285 — and the D residual is no better than the plain two-expert blend it started from. D adds
nothing on top of Kermut; AMK adds +0.0254.

**(b) Dropping Kermut from the prediction path costs about 0.025.** The best Kermut-free configuration reaches 0.66454.
That still clears our best single expert (+0.0025 over AMK) and clears Kermut itself by +0.0020 — but it is 0.023 below
the Kermut-dependent gated model and 0.019 below the two-expert blend.

**(c) The most informative comparison in the project is a by-product of this.** Two pairs, matched on member accuracy to
within 0.006, with joint gains differing tenfold:

| pair | member scores | best member | gated joint | gain over best member |
|---|---|---|---:|---:|---:|
| AMK + D (both ours, same family) | 0.66203, 0.65621 | 0.66203 | 0.66454 | **+0.0025** |
| Kermut + AMK (different families) | 0.66254, 0.66203 | 0.66254 | 0.68797 | **+0.0254** |

That is the paper's central claim — value is complementarity, not accuracy — demonstrated by a controlled pair rather
than by a correlation across thirteen overlapping points.

## 3. What we have not measured, and should

1. **A fusion with Kermut's weight forced to zero.** We know the gated pair costs 0.025, but the shipped four-expert
   fusion has never been run without Kermut. Its `0.4·Kermut + 0.4·AMK + 0.2·X` may be reweightable.
2. **X with a teacher that excludes Kermut.** X is currently 90% supervised by `0.4·Kermut + 0.5·AMK`. A version taught
   only by AMK, or trained purely on labels, would tell us how much of X's value is borrowed.
3. **A gate with Kermut-free context.** `K_*` features are four of twelve context columns. Dropping them and re-measuring
   would establish whether level-4 dependency is load-bearing or incidental.
4. **Paired intervals** for the Kermut-free variant against Kermut and against its best member. The +0.0020 and +0.0025
   above are point estimates; nothing should be claimed from them until an interval exists.

## 4. Why the dependency matters for a ProteinGym submission specifically

The new submission interface is `fit(system, training data) → score(new instances)`, a containerised model run offline
through `evedesign`. A model whose inputs include another model's predictions is not forbidden — AutoScientists' entry
starts from Kermut and adds extensions — but the dependency must be **declared and reproducible**, which means either

- shipping Kermut inside our container (its weights are public), or
- declaring Kermut's per-mutant predictions as a permitted input and documenting how they are produced.

Levels 1–3 are declarable that way. **Level 4 is the awkward one**: a gate that reads another model's per-assay spread
and cross-correlations is a subtler dependency and a reviewer may reasonably ask why the gate needs it at all.

## 5. The question I would most like answered

The project has two plausible identities and they pull in opposite directions:

**Identity A — a strong predictor that uses whatever is available.** Kermut backbone, AMK correction, gated, 0.688.
Competitive with the best entries on this benchmark, contribution is the assay-adaptive structural kernel worth +0.025
over the predictor it corrects. Dependency on Kermut is explicit and permitted.

**Identity B — a self-contained method.** AMK plus D plus a gate, 0.6645. No predictions from anyone else in the output
path. Weaker score, thin margin over the best single model, and the gate's context still imports Kermut statistics unless
those are removed too.

**Which identity should the work adopt, and if B, what would give it a contribution strong enough to justify a
submission?** Our own measurements suggest B's margin is too small to carry a method claim, and that the machinery which
makes A good is precisely the external information. If there is a way to make B interesting — a mechanism that produces
complementarity rather than borrowing it — that is the advice most worth having.

## 6. What exists to work from

- `kdd/AMK_AND_SINGLE_MODEL_FINDING.md` — AMK's provenance, the single-backbone results, gate statistics.
- `kdd/CORRECTION_ROUND3.md` — what earlier analyses got wrong about this, including the withdrawn claim that the model
  was an average of two published models.
- `kdd/headroom/` — one script per claim, runnable against the released inputs.
- Upstream: `cytolex-amk-full197-20261029-v1/single_backbone.py` (the gated model),
  `cytolex-kernel-full217` and `cytolex-kernel-readout` (the AMK kernel), all in our own project tree.
- Compute: an H100 partition and a 4090 partition; the gated model trains in minutes on precomputed features.

## 7. One correction to earlier statements, for the record

An earlier note described the AMK+D variant as having "no external dependency". That was wrong: the gate reads Kermut
statistics. A second note called the 0.6832 baseline a four-expert blend; it is `0.5·D + 0.5·Kermut`, two experts, as the
script defines it. Both are corrected here and in `AMK_AND_SINGLE_MODEL_FINDING.md`.

# How to improve the method from here

The evidence accumulated over this work points one way, and it is not the way the last several attempts went.

## What the failures say collectively

| attempt | result |
|---|---:|
| identity terms in the kernel | **−0.0130** (they hurt) |
| LLR mean arm | +0.0007 |
| embedding-level adapter (zero-init low-rank) | +0.00002 (no-op) |
| learned metric in the kernel, four defects fixed | **−0.0016 / −0.0022** (8/8 negative) |

Every attempt that tried to **learn something on top** of the existing representation was neutral or negative. Every
attempt that changed **what the kernel is fed** or **deleted a wrong term** was positive:

| change | result |
|---|---:|
| per-site sequence block instead of mean-pooled | **+0.0397** |
| removing the two identity terms | **+0.0130** |

**That is the signal.** The information is in the inputs, and this kernel's job is to organise them; adding learnable
capacity on top adds variance it cannot pay for, because a fold has a few hundred variants and the closed-form fit is
already selecting its own ridge strength.

So the next work should be **feature work**, not learning work.

## Three avenues, in order of expected value

### 1. Enrich the sequence block — the only lever measured to matter

The per-site block is worth +0.0397 over pooling, and it is currently a single ESM-C representation at one layer. Two
enrichments are already cached from earlier experiments, so neither needs new extraction:

- **Multiple layers.** L20, L30 and L33 features exist from the `esm_layers_head.py` experiments. A kernel that carries
  them as separate blocks — or as a concatenation — tests whether depth carries information the last layer discards.
- **Local sequence neighbourhood.** ±4-residue mean features exist as the `nbhd` and `combo_nbhd` variants. They were
  evaluated only as a distilled student's input earlier (0.4620 and 0.4891, both below the pool); **as a kernel block
  inside the closed-form fit they have never been tested**, and the mechanism is different: there they had to be learned,
  here they enter a similarity directly.

Expected: unknown, but this is the block where every measured gain has come from.

### 2. Add a structural block — the one information axis never tried at kernel level

`cytolex-structure-D-full217-20261006-v1/probabilities` holds per-residue structural distributions for the panel. `D`
already uses them and reaches 0.6562 alone; **AMK has none of this information.**

A third Gaussian block over structural features would be the first genuine test of "does structure help inside this
kernel". The earlier AMK+D result (+0.0025 at the gated-model level) is *not* that test: there, two fitted predictors were
mixed by a gate; here the structural similarity would enter the same fit as everything else.

This is also the only route to the thing the external review actually wanted — a metric conditioned on structural
environment — because there is nothing structural to condition on today.

### 3. Enrich the side block

The LLR + MSA block is worth +0.0105 (measured in the parallel four-cell grid). It is eight statistics at four window
scales. More scales, or statistics that describe conservation *patterns* rather than levels, is the cheapest remaining
knob.

## What I would not do

- **No more learned components on top.** Four attempts, four failures, three of them traced to specific defects and the
  last one clean. The prior should now be that this data size does not support learning a geometry.
- **No more SOTA chasing against 0.700.** The best single model here is 0.654 and the fusion reaches 0.692 only by
  combining with Kermut. There is no measured path from 0.654 to 0.70 on features alone.
- **No distillation reruns.** The measured ceiling of what the pool contains is what it is, and the earlier analysis of
  that has already been withdrawn once for panel mixing.

## The decision the user has to make

Two objectives are compatible with the evidence, and they lead to different work:

**A. A competitive single model.** Pursue avenues 1–3. A realistic target is 0.66–0.68, which would make the single model
competitive with Kermut (0.6625) and with a legitimate mechanism story: *residue-level sequence, evolutionary and
structural information combined in one closed-form kernel, minus the two identity terms that were hurting it.* Cost: a
week of experiments. Risk: each avenue may be null, as everything else has been.

**B. The measurement paper.** It is essentially complete: three-number protocol, control battery, competence floor,
allocation-vs-complementarity, the top-of-list gains, and the per-assay × per-scheme structure. The method section is
already honest — it reports a predictor assembled from existing components and says so. Under this objective the remaining
work is the description correction (AMK has no structure) and the writing, not more experiments.

**My reading: A is worth one round, because avenue 2 is a genuine question nobody has answered and because the
description of the method is currently wrong in a way that blocks any submission.** But it should be one bounded round
with a stop rule, and the paper must not wait on it.

## If avenue 2 works, the claim becomes

> A single closed-form kernel-ridge predictor over per-residue sequence embeddings, evolutionary profiles and structural
> environment, which resolves substitutions at the residue rather than the sequence and is worth about 0.04 over the
> mean-pooled alternative, with the identity terms of the original formulation removed as harmful.

That is a describable method with a measured ablation behind every clause. It is not a new architecture, and it should not
be presented as one.

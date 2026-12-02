# Where the method stands, on the panel, with intervals

Everything below is measured on the ProteinGym supervised substitution panel with the official aggregation
(UniProt then category), paired bootstraps over assays with the aggregation recomputed inside each resample.

## The method

> A single kernel-ridge predictor combining three similarity blocks — **per-residue** language-model embeddings, an
> evolutionary LLR + MSA side block, and a **structure-conditioned per-residue distribution with a local neighbourhood** —
> fitted in closed form with per-assay standardisation, a per-fold ridge strength and an LLR-linear mean arm, with the two
> exact-match indicator terms of the original formulation **removed as harmful**.

Where an assay has no structural distribution the two-block kernel is used; 35 of 217 assays take that path.

## Panel numbers

| configuration | score | assays |
|---|---:|---:|
| two-block kernel (base) | 0.639534 | 217 |
| **method**, structure where available | **0.648052** | **217** |
| method on the 182 with structure | 0.651978 | 182 |
| mean-pooled sequence block instead of per-site | 0.6143 | 215 |
| structure alone, no language-model block | 0.5425 | 182 |

## Every clause of the method is an ablation

| change | size | interval |
|---|---|---|
| per-residue sequence block instead of mean-pooled | **+0.0397** | shard-consistent |
| removing the two identity terms | **+0.0130** | shard-consistent |
| evolutionary side block (LLR + MSA) | +0.0105 | four-cell grid |
| **structural block + local neighbourhood** | **+0.0085** | **[+0.0044, +0.0127]**, P(>0)=1.000, n=217 |
| LLR mean arm over a constant | +0.0007 | — |

## What was tried and failed, which is what makes the above credible

| attempt | result |
|---|---:|
| identity terms in the kernel | −0.0130 |
| embedding-level adapter, zero-initialised | +0.00002 (no-op) |
| learned low-rank metric in the kernel, four defects fixed | −0.0016 / −0.0022, **8 of 8 configurations negative** |
| distillation of the pool into a single student | not pursued; the pool ceiling argument it rested on was withdrawn |

**The pattern is the finding: every change to what the kernel is fed helped, every attempt to learn something on top of
it did not.** With a few hundred variants per fold and a closed-form fit that selects its own ridge strength, there is no
room to estimate a geometry — there is room to hold more information.

## Comparison with the published baseline

| model | score |
|---|---:|
| Kermut (published leader on this panel) | 0.6625 |
| **this method** | **0.6481** |
| mean-pooled equivalent of this method | 0.6143 |
| shipped four-expert fusion | 0.6917 |

**The method is below Kermut on raw score**, and that should be stated plainly rather than hidden behind the ablation. What
the ablation establishes is a *mechanism*: residue-level resolution, evolutionary profiles and structural environment each
carry information a mean-pooled sequence kernel does not, worth about 0.06 in total against that kernel.

## What is still open

1. **One seed.** Every interval above comes from a single trained configuration; seed variance is unmeasured for this
   method, though the closed-form fit has no random initialisation to speak of.
2. **λ fixed at 0.1** rather than re-selected per configuration, and 0.1 sits at the edge of the grid, so the true optimum
   may lie beyond it.
3. **The structural features are a summary, not the full 3D environment** — log-probabilities of a structure-conditioned
   model plus a ±4 neighbourhood. Coordinates and distances are available and unused.
4. **A paired comparison against Kermut on the same folds** has not been run. That is the number a reviewer will ask for
   first, and it is the next thing to compute.
5. **Sequence-block enrichment** (multiple ESM layers, ±4 sequence neighbourhood) is cached and untested as a kernel block.

# 217-assay panel baseline, and the first adapter attempt fails

Both experiment sets ran on four H100 shards. Aggregate across shards; per-shard means are averaged, so the panel figure
is 215 of 217 assays (two produced no qualifying folds).

## The panel baseline

| sequence block | mean arm | identity terms | score |
|---|---|---|---:|
| **per-site ESM-C** | **LLR** | **off** | **0.6540** |
| per-site ESM-C | constant | off | 0.6533 |
| per-site ESM-C | LLR | on (current AMK) | 0.6411 |
| per-site ESM-C | constant | on | 0.6389 |
| pooled ESM-2 | LLR | off | 0.6143 |
| pooled ESM-2 | constant | off | 0.6120 |
| pooled ESM-2 | LLR | on | 0.6066 |
| pooled ESM-2 | constant | on | 0.6035 |

Three effects, all at λ = 0.1, which is where every configuration peaks:

| contrast | size |
|---|---:|
| per-site over pooled | **+0.0397** |
| removing the identity terms (LLR arm) | **+0.0130** |
| removing the identity terms (constant arm) | **+0.0144** |
| LLR arm over constant mean | +0.0007 |

**Granularity is the one surviving positive difference from Kermut: +0.0397 on the full panel.** The identity terms cost
0.013 and the LLR mean arm is worth about nothing.

## The adapter fails

The structure-conditioned transform (zero-initialised, inner support/query training by position, rank 16, 30 epochs,
perturbation scale 0.05) was run against the same baseline on the same shards:

| shard | adapter | baseline | difference |
|---|---:|---:|---:|
| 0 (55 assays) | 0.6382 | 0.6418 | **−0.0036** |
| 55 (53) | 0.6347 | 0.6385 | **−0.0038** |
| 110 (55) | 0.6792 | 0.6799 | **−0.0007** |
| 165 (52) | 0.6536 | 0.6558 | **−0.0022** |
| **mean** | **0.6514** | **0.6540** | **−0.0026** |

**Every shard is negative; the transform loses about 0.0026.** Zero-initialisation guarantees it starts at the baseline,
so this is the adapter actively learning something that fails to transfer to the held-out fold.

## Why it probably failed, in order of likelihood

1. **The inner objective is not the outer metric.** The adapter is trained on Huber loss over inner query variants, but
   the evaluation is Spearman on the outer test fold. Gains in squared error need not improve a ranking, and the paper's
   own measurements say the two come apart.
2. **Splitting by position removes the information the kernel needs.** The inner task asks the adapter to predict query
   positions from support positions only, while the outer task has all training positions available. A transform that
   helps when half the positions are missing is not obviously the transform that helps when they are present.
3. **The perturbation is small and the capacity untuned.** Scale 0.05 with rank 16 and 30 epochs was a first guess. A
   negative result at one operating point does not close the idea, but it does mean the idea is not free.
4. **The side block may not carry the conditioning signal.** The context vector is the 9-dimensional evolutionary side
   block plus substitution identity, LLR and position. Nothing in it describes the structural environment, which is what
   the review's proposal actually wanted to condition on — **AMK has no structural featurisation to condition on.**

## What this means

**The measurable difference from Kermut is now settled and it is granularity, +0.0397.** Everything else tested —
identity terms, the LLR mean arm, and a learned metric — is neutral or negative.

That makes the honest method contribution narrow and defensible: *a kernel-ridge predictor whose sequence block is
residue-level rather than mean-pooled, which is worth about 0.04 over the pooled alternative in an otherwise identical
kernel, and whose two identity terms should be removed.*

It also means the ambitious version of the proposal — learn which mutations should be similar, conditioned on structure —
**cannot be built as specified, because there is no structural conditioning available in this method.** Building it would
require adding a structural featurisation first, which is a different project and would no longer be a modification of
AMK's kernel.

## What I would try next, cheaply, before abandoning the adapter

- **Train on the metric being reported**: a differentiable Spearman surrogate, or an inner selection that ranks candidate
  adapters by inner Spearman rather than Huber loss.
- **Inner tasks that keep positions available**, e.g. split by mutation identity or at random, so the inner and outer
  regimes match.
- **Remove the position-isolation**, which was the proposal's main requirement for testing cross-site transfer but may be
  exactly what makes the inner task unrepresentative.
- **Add a genuine structural featurisation** (per-residue burial, a ProteinMPNN-derived context) if the conditioning is to
  be tried at all — without it the adapter has nothing to condition on that the kernel does not already see.

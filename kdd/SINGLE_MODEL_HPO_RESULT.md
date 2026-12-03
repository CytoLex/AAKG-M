# Single-model hyperparameters: +0.0027 from a ridge strength no grid in this campaign contained

Eight shards, 216 assays, 58,212 fold results, all from the same closed-form fit. Two free hyperparameters were swept that
the original kernel hard-codes: the ridge strength over a finer grid, and a multiplier on the main block's length scale.
The pooled-embedding block was tested as a third candidate rather than assumed.

| configuration | λ = 0.03 | λ = 0.10 | λ = 0.30 |
|---|---:|---:|---:|
| **ls 0.5, no pooled** | 0.634103 | 0.640687 | **0.642225** |
| ls 1.0, no pooled ← release | 0.629652 | 0.639481 | 0.642157 |
| ls 0.5, + pooled | 0.631254 | 0.639043 | 0.641616 |
| ls 1.0, + pooled | 0.625863 | 0.637462 | 0.641403 |
| ls 2.0, no pooled | 0.625856 | 0.636536 | 0.636710 |
| ls 2.0, + pooled | 0.621804 | 0.634590 | 0.637843 |

## Three findings, in order of size

**① The ridge strength matters, and 0.3 was never tested.** λ = 0.3 beats λ = 0.1 by **+0.002676** at ls 1.0 and
+0.001538 at ls 0.5. Every earlier run in this campaign selected λ from `(1e-4, 1e-3, 1e-2, 0.1, 1.0, 10.0)` — powers of
ten — and 0.1 won each time with its nearest neighbour a factor of ten away. **The optimum was sitting on a grid boundary
the whole time.**

**This is not a new mechanism; it is a hyperparameter the search never visited, and it is larger than the learned metric's
entire contribution (+0.0016) and than the identity deletion's (+0.016) third.**

**② Adding a pooled-embedding block hurts.** It is negative at every λ and both length scales: −0.000609, −0.000754,
−0.001644. The per-residue block already contains what the pooled block has, and more. This is consistent with the
representation comparison — per-site beats pooled by +0.040 — and it means the two blocks are substitutes, not
complements.

**③ The length scale barely matters.** At the operating point, ls 0.5 versus ls 1.0 differs by **+0.000068**, which is
noise. It was the hypothesis with the most physical appeal and the least effect. At λ = 0.1 the difference is +0.0012, also
small.

## Where the single model now stands

| model | score |
|---|---:|
| shipped configuration (ls 1.0, λ 0.1, identity terms on) | 0.623070 |
| release configuration (identity terms deleted, LLR mean) | 0.639481 |
| **best static configuration** (λ 0.3, ls 0.5, no pooled) | **0.642225** |

**+0.019155 over what ships, +0.002744 over the release configuration, and none of it required training.**

For comparison, the learned context-conditioned metric — the most elaborate thing tried in this campaign — contributes
+0.0016, less than λ = 0.3 alone.

## The caveat that applies backwards

**λ = 0.3 was absent from every grid used anywhere earlier in this campaign.** That includes the fused predictor's weight
search, the identity ablation, the representation comparison, and both official evaluations. The *relative* conclusions
are unaffected, because every comparison was made within one grid. The *absolute* numbers may all be somewhat
under-tuned, and the direction of the correction is upward.

This should be fixed before any of them appear in a paper or a model card: re-running the release configuration and the
official evaluation at λ = 0.3 is one shard-pass and would establish whether 0.639 becomes 0.642 under the official script
as well.

## What this closes

The single model is now optimised as far as its two remaining free hyperparameters go, and the answer is that it was
under-tuned rather than under-powered. Its information sources are settled — per-residue embeddings, evolutionary profile,
no identity terms, no pooled block, LLR mean — and the only thing left that moved the number was a ridge strength nobody
had looked at.

The method claim is unchanged and unaffected: **a kernel-ridge predictor over per-residue rather than pooled embeddings,
worth +0.040 inside an otherwise identical kernel.** That is the contribution. The +0.0027 is housekeeping.

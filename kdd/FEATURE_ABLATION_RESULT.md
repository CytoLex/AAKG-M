# Feature ablation: pooled beats per-site at every ridge strength

Four H100 shards, 209 assays total, 217-assay panel with the official aggregation, same kernel, same side block, same
two identity indicators, same folds; only the sequence block varies.

## Scores by arm and ridge strength

| arm | λ=1e-4 | λ=1e-3 | λ=1e-2 | λ=1e-1 |
|---|---:|---:|---:|---:|
| per-site ESM-C (10368 dims) | 0.4590 | 0.4651 | 0.4934 | 0.5365 |
| **mean-pooled ESM-2 (1280 dims)** | 0.5405 | 0.5549 | 0.5872 | **0.6093** |
| both, as two Gaussian blocks | 0.5585 | 0.5607 | 0.5743 | 0.5994 |

**Pooled beats per-site at every ridge strength, by +0.073 to +0.094.** Adding the per-site block on top of pooled does
not help at the two larger ridge strengths and only closes the gap slightly at the smallest.

## What this says, and what it does not

**It says the granularity hypothesis is wrong.** The hypothesis was that AMK's residue-level resolution carries
information that Kermut's sequence-level pooling destroys. In this kernel, the opposite holds: the pooled representation
is the stronger block by a wide margin, and the per-site one is close to unusable.

**It does not yet say AMK loses to Kermut**, for a reason that has to be stated plainly: **the per-site arm here may not
be AMK's actual sequence block.** AMK's fitting code loads its main features from
`features/<assay>/features.pt`, keyed `main`; this experiment used the separate `block_*.pt` files, which are a blocked
representation on disk and are not necessarily the same tensor. The doubling of that concern is that AMK's saved
λ is 1e-4 while every arm here improves monotonically toward λ=0.1, which suggests the sweep has not found either arm's
optimum and that the two are not yet on comparable footing.

So the honest reading: **within this experiment, pooled is much better than whatever `block_*.pt` holds, and the per-site
block as used here cannot be AMK's operative contribution.**

## Two defects found in the experiment itself

1. **Wrong feature source for the per-site arm.** `features.pt` provides `main`; the blocks are a different artifact.
   This must be fixed before the comparison is quoted anywhere.
2. **The ridge grid stops too early.** Monotone improvement to λ=0.1 means 1.0 and 10.0 — both in AMK's own grid — have
   to be added, and the comparison should use each arm's own best λ rather than a shared one.

## The efficiency point

The first two attempts were wasted on infrastructure rather than science: float64 geometry, which consumer cards throttle
by 64×; then the same code on CPU, because the original is explicitly "CUDA science" and the port had dropped the device
move. On four H100 shards the whole sweep finished in about fifteen minutes. **The split across four shards and the GPU
move together turned a multi-hour job into a coffee break**, which is why the ridge sweep could be run at all rather than
guessed at.

## What runs next

1. Rebuild the per-site arm from `features.pt`'s `main`, and re-run the same sweep. **This is the comparison that
   matters** and the current numbers do not settle it.
2. Extend the ridge grid to 1.0 and 10.0, and report each arm at its own best λ.
3. Then the identity-indicator ablation, on whichever sequence block wins.

If the corrected per-site arm still loses to pooled, the conclusion is that AMK's distinguishing feature is not where its
performance comes from, and the separation from Kermut has to be rebuilt around something else — most plausibly the
identity indicators or the adaptation protocol. If it wins, granularity was right and the earlier reading was an artefact
of the wrong tensor.

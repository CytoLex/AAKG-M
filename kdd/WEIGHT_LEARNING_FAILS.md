# Learning how to combine the blocks: two attempts, both negative

Equal weighting of the information blocks is arbitrary, and it is the one thing Kermut does that this method does not —
Kermut learns its mixture weight π. Both natural versions of "learn it" were tried. Neither works.

## Attempt 1: weights per assay-fold

Selected by an inner split of each training fold, split by position so the choice cannot exploit local proximity, then
applied to a refit on all of the fold. Ridge 0.3.

| shard | equal | learned per fold | difference |
|---|---:|---:|---:|
| 0 | 0.653239 | 0.659494 | **+0.0063** |
| 55 | 0.614821 | 0.590678 | **−0.0241** |
| 110 | 0.680822 | 0.690249 | **+0.0094** |
| 165 | 0.664381 | 0.666561 | +0.0022 |
| **mean** | **0.653316** | **0.651746** | **−0.0016** |

Three shards improve by 0.002 to 0.009; one falls by 0.024. The learned structure weight averaged 0.28 against the equal
0.33, so the selection does move — it simply moves unreliably.

## Attempt 2: one weight vector for the panel

This is what Kermut actually does — a single π, not one per assay. Every fold scores all 61 candidate vectors on its inner
split, the mean inner score per vector is accumulated across the panel, and the single best vector is applied everywhere.

| shard | equal | global weights | difference |
|---|---:|---:|---:|
| 0 | 0.653239 | 0.642714 | **−0.0105** |
| 55 | 0.614821 | 0.605779 | −0.0090 |
| 110 | 0.680822 | 0.689168 | +0.0083 |
| 165 | 0.664381 | 0.669960 | +0.0056 |
| **mean** | **0.653316** | **0.651905** | **−0.0014** |

The selected vector was **(main 0.6, side 0.2, structure 0.2)** on three of four shards — it down-weights structure below the
equal 0.33, and it loses exactly where the structural contribution is largest. Global selection is more stable in sign than
per-fold selection and still slightly worse.

## The ledger on "beat Kermut"

Six distinct attempts to improve on the equal-weight three-block kernel:

| attempt | result | interval |
|---|---:|---|
| learned low-rank metric in the kernel | −0.0016 / −0.0022, 8/8 negative | — |
| embedding adapter | +0.00002 | no-op |
| identity terms (present vs removed) | −0.0130 | — |
| second per-site block | **+0.0042** | [+0.0019, +0.0065] ✓ |
| difference block (mut − WT) | +0.0019 | [−0.0005, +0.0044] ✗ |
| block weights, per fold | −0.0016 | shard-unstable |
| **block weights, global** | **−0.0014** | shard-inconsistent |

**One lever in seven is positive and established: adding a second per-site representation for +0.0042.** Everything else is
neutral or negative.

**Nothing in this campaign beats equal weighting.** That is now a replicated finding rather than a single failed idea: at
roughly three hundred variants per fold, with a closed-form fit that already selects its own ridge strength, there is no
signal to support a learned combination rule.

## What that means for the goal

The best established configuration is the equal-weight three-block kernel at **0.6481**, which is at **statistical parity
with Kermut (0.6570)** but not above it. Adding the one positive lever — the second per-site block — would give an
estimated **0.652**, still below Kermut's point estimate, and that combination has not been run at ridge 0.3.

**To actually pass Kermut, the remaining honest options are narrow:**

1. **Combine the only established positive lever** (second per-site block, +0.0042) with the best configuration, and measure
   whether the two gains add. Estimated 0.652 against 0.657.
2. **Close the coverage gap.** 35 of 217 assays run the two-block kernel, which is 0.0148 worse than Kermut. If structural
   features existed for those assays the panel figure would rise by roughly 0.002.
3. **Attack the Activity category**, where the entire deficit sits (−0.0186 on 34 assays) and where the method wins only a
   third of the time.

**What is not an option is another learned component.** Six attempts, one positive, and the positive one is not learning —
it is more information.

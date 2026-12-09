# The η sweep: the optimal weight is a tenth on a strong base and full on a weak one

**Adding a block at equal weight was never the same experiment as adding it as a correction.** The kernel now takes a weight per block, the
projection enters at η, and both bases are swept on identical folds with protein-disjoint training.

## Weak base, `seq + evo` (0.733810)

| η | increment | 95% interval | won |
|---:|---:|---|---:|
| 0.05 | +0.001221 | [+0.001089, +0.001353] | 197 / 212 |
| 0.1 | +0.002129 | [+0.001898, +0.002361] | 197 / 212 |
| 0.2 | +0.003441 | [+0.003051, +0.003831] | 195 / 212 |
| **1.0** | **+0.007085** | [+0.006146, +0.008025] | 192 / 212 |
| untrained, η = 0.1 | +0.002229 | [+0.001694, +0.002763] | 163 / 212 |

**On the weak base more is better, and supervision only separates at full weight.** At η = 0.1 the trained projection is worth +0.00213 and the
**untrained one +0.00223 — indistinguishable.** The 3.5× supervision advantage appears only at η = 1.0.

## Strong base, `main + seq + evo` (0.760690)

| η | increment | 95% interval | won |
|---:|---:|---|---:|
| 0.05 | +0.000176 | [+0.000123, +0.000230] | 167 / 212 |
| 0.1 | +0.000310 | [+0.000223, +0.000397] | 167 / 212 |
| **0.2** | **+0.000447** | **[+0.000314, +0.000579]** | 161 / 212 |
| 1.0 | +0.000152 | [−0.000219, +0.000522] | 111 / 212 |

**On the strong base the ordering reverses: full weight fails and a small correction is the only thing that works.** η = 0.2 gives
+0.000447 with an interval excluding zero, and 161 of 212 assays won — **a 76% win rate on an increment of four ten-thousandths.**

## What this changes

**The "71% of the gain is supervision" result was measured at η = 1.0 and does not survive the sweep.** At the small η that is optimal for the
strong base, the trained and untrained projections are not distinguishable on the weak base, and the random control at the strong base has not
been run yet. **That run is in flight**, and until it lands the supervision claim is conditional on the weight.

**And the optimal weight is base-dependent, which is itself a finding.** A block that is a third of the kernel is a *competing model*; a block
that is a fifth is a *correction*. **The method wants a correction on a strong base and a competitor on a weak one**, and that is the same
distinction the review drew — the small addition fixes something, the large one competes.

## What stays solid

**The projection's value on a weak base is not in doubt**: +0.0071 at full weight, 192 of 212, under protein-disjoint training. **What is now in
doubt is the attribution of that value to supervision** rather than to any added distance, and the answer depends on η in a way the earlier
single-point measurement could not see.

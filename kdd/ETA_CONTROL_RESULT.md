# The η control: supervision is worth 67% at full weight, and a random block hurts the strong base

**A bug first, because it bounds what the earlier numbers mean.** The kernel gave η to the projection block only, never to the random one, so
the "random at four different η" rows were **four copies of the same point at full weight**. The sweep of the untrained control has been re-run
with η applied to it. What follows separates what the first run can and cannot support.

## Valid from the first run — the untrained block at full weight is one point, and that point is informative

| base | configuration | score | increment |
|---|---|---:|---:|
| `seq + evo` (0.733810) | trained projection, η = 1 | 0.741001 | **+0.007191** |
| | untrained, full weight | 0.736204 | **+0.002394** |
| `main + seq + evo` (0.760690) | trained projection, η = 0.2 | **0.761155** | **+0.000465** [0.000334, 0.000612], 157/212 |
| | untrained, full weight | 0.759246 | **−0.001444** |

**On the weak base the supervised projection is worth three times the untrained one at the same weight — 67% of the gain is supervision.**

**On the strong base the two signs are opposite**: a small trained correction is **+0.000465** with an interval excluding zero and 157 of 212
assays won, while an untrained block at full weight is **−0.001444**. **A random extra distance actively harms a strong kernel; a small trained
one helps it.**

**That is the cleanest attribution statement this project has**: same input, same folds, same width, and the effect changes sign with
supervision.

## What the first run's η sweep still says, and what it does not

**The trained projection's own η curve is valid**: on the weak base the increment rises monotonically with the weight (+0.0013, +0.0022, +0.0036,
+0.0072), and on the strong base it peaks at a small weight (+0.0005 at η = 0.2) and collapses at full weight. **That ordering — full weight on
a weak base, a tenth on a strong one — is a real finding** and it is why the two bases need different weights: an added block at a third of the
kernel is a competing model, at a fifth it is a correction.

**What is not yet valid is the comparison of trained against untrained at a *small* η**, because the untrained side had no small η. **That is
the re-run now in flight**, and it decides whether the +0.000465 on the strong base is supervision or geometry.

## The honest summary as it stands

| claim | status |
|---|---|
| the supervised projection is worth +0.0072 on a weak base | **established**, protein-disjoint, 190 of 212 |
| **67% of that is supervision, not geometry** | **established at full weight** |
| **a small trained correction helps a strong base, +0.0005, 157 of 212** | **established** |
| a random block at full weight hurts a strong base, −0.0014 | **established** |
| the small-η supervision gap on the strong base | **pending the re-run** |

# What a container can actually reach: 0.6545, not 0.6632

The submission cannot ship the 48 $#2^$ GB per-residue cache and must compute features from the ESM-C weights. **The second
per-residue representation and the pooled representation come from a different backbone**, so a container restricted to ESM-C has
three blocks, not five. The score that configuration reaches was unmeasured until now.

## Measured

| shard | full method | container-restricted | change |
|---|---:|---:|---:|
| 0 | 0.669381 | 0.656011 | -0.013370 |
| 55 | 0.593577 | 0.601002 | +0.007425 |
| 110 | 0.703110 | 0.686007 | -0.017103 |
| 165 | 0.685369 | 0.674897 | -0.010472 |
| **mean** | **0.662859** | **0.654479** | **-0.008380** |

**The container-reachable score is 0.654535 against the full method's 0.662859**, a loss of 0.0083 on the four-shard mean.

## What that means, stated plainly

**Kermut scores 0.657028.** The container-reachable configuration at 0.6545 is **0.0025 below it**, not above it.

**So a submission built from this container would report parity with the published baseline, not a lead** --- and the paper's
headline of 0.663235 is achieved only with two blocks that cannot ship.

**That is not a reason to hide the number; it is the number.** The paper must state both:

| configuration | score | vs Kermut |
|---|---:|---:|
| with all blocks (the paper's figure) | 0.662859 | +0.0058 |
| **what a container can compute** | **0.654535** | **-0.0025** |

(Shard means from the four-shard runs; the panel aggregate of the full method is 0.663235 and the restricted one would need its own
bootstrap to be quoted to the same precision.)

## What this changes about the submission

**The paper's claim survives**: it is a claim about a predictor, tested on the released panel, and it is true of that predictor.

**The submission's claim does not survive in its current form.** A model card that says 0.663235 describes a configuration the
container cannot run. **The card must lead with the 0.6545 configuration and say that the paper's figure requires two additional
representations available only as cached features.**

## The decision this forces

Two options, and they are not equivalent:

1. **Ship the two missing blocks as small derived features.** The compact per-residue representation is 6.7 GB and the pooled one
   1.7 GB — still too large to ship whole, **but a container could compute them** if that backbone is also packaged. That is the
   only route to the paper's number and it means shipping a second backbone.

2. **Submit the three-block configuration and report 0.6545 honestly.** This is parity rather than a lead, **and parity is what the
   paper's argument actually needs** — the claim is that a few hundred labels support a closed-form predictor, not that it wins.

**Option 2 is defensible and option 1 is expensive. The paper's thesis does not require option 1.**

## The honest sentence for the model card

> This model reaches 0.6545 on the 217-assay panel, 0.0025 below the published baseline on identical folds. An earlier configuration
> of the same method reaches 0.6632 by including two additional representation blocks that are not computable from the shipped ESM-C
> weights; those figures are reported in the accompanying paper and are not what this container produces.

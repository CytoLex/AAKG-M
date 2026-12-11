# The comparison the review demanded, and it halves the claim: the factored term is +0.0008 over the base, not +0.0040

**`factored − ordinary` is not `factored − K_0`.** If the ordinary projection is itself negative on a strong base, then "factored beats ordinary" can be true while
"factored improves the method" is nearly false. **Both arms have now been run against the base itself.**

Four arms, identical folds, identical episodes, identical kernel and ridge, one shard complete (`qd-120`, 32 assays, four blocks):

| arm | official aggregate | against `K_0` |
|---|---:|---:|
| **`none` — `K_0` alone** | **0.679743** | — |
| ordinary projection | 0.679551 | **−0.000192** |
| **factored substitution term** | **0.680576** | **+0.000833** |
| factored, per-position rotations | 0.677196 | **−0.002547** |
| factored + within-site supervision | 0.680634 | +0.000891 |

## Three things this settles

**① The ordinary projection is slightly harmful on a strong base, not merely useless.** −0.0002. **So the headline `factored − ordinary = +0.0040` is mostly the ordinary arm losing, and the claim built on it was too generous.**

**② The factored term does still improve the base, but by +0.0008 rather than +0.0040.** A five-fold reduction. **It is positive, it is small, and the paper must say `+0.0008 over the base` and `+0.0040 over the ordinary projection` as two different numbers rather than quoting the larger one.**

**③ And the per-position rotation is the first genuine mechanism evidence.** Applying an independent random orthogonal transform per position — which preserves every distance *within* a position and every vector norm, and changes only the alignment of response coordinates *between* positions — costs **−0.0025**, taking the arm from +0.0008 to −0.0025 against the base.

**So the factored term's advantage does depend on a coordinate frame shared across positions**, which is the cross-position transfer the method claims. **This is a mechanism result rather than a relabelling artefact**: unlike the amino-acid permutation, a per-position rotation is not something the learnable parameters can undo, because the rotations differ by position.

## What it costs the paper and what it leaves

**The claim that this component meaningfully improves protein-fitness prediction is gone.** +0.0008 on the official aggregate is not a result to build a method section on.

**What survives is smaller and better supported**: a factored substitution representation carries a cross-position response frame that a per-position rotation destroys, worth +0.0008 over the base on this shard, with the mechanism now demonstrated by an intervention rather than argued from a comparison whose control was itself negative. **One shard is one shard** — the other three are still running and the number may move; the direction of the two corrections will not.

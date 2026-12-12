# The control is at its own best and the factorisation still loses: what the method claim reduces to

## Three learned arms, same inputs, same within-site supervision, three shards

| shard | `K_0` | factored | factored + sup | MLP + sup | **wide MLP + sup** |
|---|---:|---:|---:|---:|---:|
| bc-0 | 0.613761 | 0.617353 | 0.618028 | 0.620540 | **0.620653** |
| bc-60 | 0.701649 | 0.705068 | 0.705527 | 0.706093 | 0.705746 |
| bc-120 | 0.669529 | 0.670928 | 0.670937 | 0.670288 | 0.670425 |
| **mean vs `K_0`** | | +0.002721 | **+0.003184** | **+0.003994** | **+0.003962** |

**And the widening does nothing: +0.003994 at the narrow width, +0.003962 at twice the width.** So the MLP is saturated, **the control is at its own best, and at
that best it is ahead of the factored form by about eight ten-thousandths.**

## The verdict

**The factored substitution representation is not the source of the gain.** A plain MLP with the same inputs, given the same within-site supervision, matches or
beats it, and giving that MLP more capacity does not improve it — so the comparison is not one against an under-resourced learner.

**What pays is the within-site supervision.** The factored form supplies a comparison between substitutions at a position as a consequence of its algebra; the MLP
needs one extra loss term for the same thing. **That is a convenience and it is worth stating as one.**

## What the paper says, and it is accurate

> an ordinary linear projection is worth −0.0003 over 182 assays; **a learned substitution representation is worth +0.0032 with a protein-clustered interval of
> [+0.0015, +0.0050] that excludes zero and every resample positive**; **a plain MLP given the same within-site supervision reaches +0.0038, so what pays is the
> supervision rather than the parameterisation**; and destroying the cross-position coordinate frame costs the factored form 0.0070.

**Every clause of that is measured**, and the third clause is the one that costs the method its novelty claim. **The abstract already carries it, which is why the
paper is honest rather than wrong.**

## What this leaves as a contribution, stated without inflation

**① The measurement.** A carefully controlled statement about a class of predictor: what the representation is worth, what an ordinary learned projection is
worth (nothing), what cross-protein supervision is worth, and what is worth nothing at all. **That is a measurement paper, and the base-relative interval on 182
assays is its strongest number.**

**② The single predictor.** One kernel, one solve, no configuration averaging, and it beats the five-predictor average it replaces at $p=0.0002$. **That is a
structural result and it does not depend on the factorisation.**

**③ And a negative that is worth publishing**: the factored parameterisation is a natural-looking inductive bias for substitution effects, **and it does not buy
anything over a generic learner once both are supervised.** That is the kind of finding that saves other people the work.

## What I would not do

**Would not add a mechanism argument to the factored form.** Three separate controls have now failed to support one: the amino-acid permutation was vacuous, the
rotation shows its gain depends on cross-position geometry but the MLP reaches the same place without that geometry, and at equal supervision it loses.
**The honest paper reports the controls and does not build on them.**


## And the width result has a second reading that supports the same conclusion

**Without supervision the wider MLP is *worse* than the narrow one** (−0.000538 across three shards, and −0.002931 on the first), **while with supervision the two
are equivalent** (−0.000032). **So capacity is not the bottleneck at any width** — adding it hurts when the model is unsupervised and does nothing when it is
supervised.

**That closes the loop on "the control was under-resourced"**: the control is not under-resourced, it is under-*supervised*, and once the supervision is there
the architecture stops mattering. **Which is the same statement as the verdict above, arrived at from the other direction.**

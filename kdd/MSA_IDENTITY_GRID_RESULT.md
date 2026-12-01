# The identity terms cost our own model 0.0104, and the MSA block is worth 0.0105

Full 213-assay panel, 651 assay-by-scheme units, UniProt-then-category aggregation, λ from the stored inner-CV selection.
Blocks are computed once per fold and combined, so the four cells differ only in which kernel terms are present.

| configuration | MSA | WT+mut identity | score |
|---|---:|---:|---:|
| **A10** | **on** | **off** | **0.641853** |
| A11 = current AMK | on | on | 0.631417 |
| A00 | off | off | 0.631371 |
| A01 | off | on | 0.620853 |

## What the four cells separate

| comparison | value |
|---|---:|
| MSA contribution, identity held off (A10 − A00) | **+0.0105** |
| **identity contribution, MSA held on (A11 − A10)** | **−0.0104** |
| net gain from removing the identity terms (A10 − A11) | **+0.0104** |
| identity contribution with MSA off (A01 − A00) | −0.0105 |

**The two components do not cooperate; they trade.** With MSA present the identity terms cost 0.0104, and without MSA
they cost 0.0105, so their contribution is negative in both settings and roughly constant in size. The MSA block, by
contrast, is worth +0.0105 when the identity terms are absent — and worth exactly nothing when they are present
(A11 ≈ A00). The identity terms are cancelling the MSA signal.

**Our own best AMK configuration is therefore not the one we ship.** Dropping two kernel terms gives 0.6419 instead of
0.6314.

## The global-shrinkage control, which the review asked for

Uniform shrinkage of the mutant-identity term toward a diagonal, with no MSA and nothing learned:

| a | score | vs AMK |
|---:|---:|---:|
| 0.00 (= AMK) | 0.631417 | — |
| 0.25 | 0.630784 | −0.0006 |
| 0.50 | 0.629328 | −0.0021 |
| 0.75 | 0.628402 | −0.0030 |
| 1.00 | 0.623051 | −0.0084 |

Shrinkage is monotonically worse, so the identity term's problem is not "too strong a prior of the right kind" — reducing
its magnitude does not help. What helps is removing it, which the shrinkage family cannot express. Any learned
evolution-conditioned gate therefore has to beat **0.6419**, not 0.6314, and it has to do so against a simpler
alternative that already gains 0.0104 by deletion.

## Caveats, stated plainly

1. **These absolute values are not comparable to the paper's 0.662 for AMK.** This run aggregates UniProt then category;
   the stored `result.json` files aggregate by category only. The relative comparisons inside this table are valid
   because every cell shares one aggregation, one λ policy and one panel; the absolute numbers are not.
2. **One seed, and λ inherited** from the stored selection rather than re-selected per configuration. Since removing
   kernel terms changes the matrix's scale, a re-selection check is owed before these numbers are quoted.
3. **A10 is not yet a validated model.** It is the same fitted `alpha` family with two terms removed from the kernel,
   which is a well-defined estimator, but it has not been run through the official evaluation script or reported with an
   interval.

## What this changes

The proposal assumed the identity terms were a candidate for *conditioning* — making the shared-mutant prior depend on
evolutionary context. The measurement says something more basic first: **in their current form they are harmful, and the
MSA block already carries the information they were meant to contribute.** Work on conditioning them is premature until
that is understood.

The immediate consequence for any submission is concrete: a one-term deletion improves our own expert by 0.0104, which
is larger than the entire margin several of the earlier attempts were chasing.

**Next**: re-select λ for A10 and A11 and confirm the ordering survives; then report A10 with a paired interval against
AMK. If it holds, the shipped expert should be the deletion, and the paper's §4 ablations need the identity terms
described as a cost rather than a component.

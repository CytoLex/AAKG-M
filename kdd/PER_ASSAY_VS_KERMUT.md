# The parity is wins and losses cancelling, not uniform closeness

Decomposition of the comparison in `VS_KERMUT_RESULT.md`, on the 182 assays where the method uses structure. Same folds,
same variants, same aggregation.

## The spread is eleven times the mean

| statistic | value |
|---|---:|
| assays | 182 |
| **wins / losses** | **86 / 96** |
| mean difference | −0.004126 |
| median difference | −0.003796 |
| **standard deviation** | **0.046287** |
| interquartile range | [−0.0310, +0.0189] |
| assays differing by more than 0.05 | 36 |
| assays differing by more than 0.10 | 8 |

**The mean is −0.004 and the standard deviation is 0.046.** The two systems are not close on each assay; they are far apart
in both directions and the average cancels. Any statement that they "perform similarly" has to be read as a statement about
an aggregate of a very heterogeneous exchange, and the paper should say so in exactly those words.

The extremes are symmetric: the largest win is +0.192 and the largest loss −0.169. Neither system dominates; they trade
assays.

## Where the loss is concentrated

**By category:**

| category | n | method | Kermut | difference | wins |
|---|---:|---:|---:|---:|---:|
| **Activity** | 34 | 0.5946 | 0.6132 | **−0.0186** | 11/34 |
| Binding | 11 | 0.5943 | 0.5863 | +0.0079 | 5/11 |
| Expression | 12 | 0.6766 | 0.6798 | −0.0032 | 7/12 |
| OrganismalFitness | 59 | 0.5772 | 0.5795 | −0.0023 | 26/59 |
| Stability | 66 | 0.8162 | 0.8167 | −0.0005 | 37/66 |

**The entire deficit sits in Activity**, where the method wins only a third of assays. Stability and organismal fitness are
level. That is a specific, checkable statement and a reviewer will accept it far more readily than a panel average.

**By split scheme — and this is the most interesting result in the decomposition:**

| scheme | difference | wins / 910 |
|---|---:|---:|
| **fold_contiguous_5** | **−0.0263** | 443 |
| fold_modulo_5 | **+0.0095** | 524 |
| fold_random_5 | +0.0045 | 496 |

**The method is better than Kermut on random and modulo splits and worse on contiguous by 0.026.** Contiguous is the scheme
that holds out whole stretches of sequence, so it is the one testing transfer to regions unlike anything in training.

**This is consistent with the mechanism the method rests on.** Per-residue features and a ±4 structural neighbourhood
describe a local environment; when the training set contains neighbouring positions, that description transfers well, and
when the whole region is held out it transfers badly. **The advantage and the disadvantage have the same cause**, and that
is a more interesting claim than a net average of zero.

It also lines up with the paper's existing competence-floor measurement, where performance degrades monotonically with
distance from what the training pool covers.

## What the paper should say

1. **Parity on the aggregate, with the spread stated**: 86 wins, 96 losses, standard deviation 0.046 against a mean of
   −0.004. Not "similar performance".
2. **The deficit is in Activity**, and elsewhere it is level.
3. **The method wins on random and modulo splitting and loses on contiguous**, which is the signature of a local
   representation and is the honest way to describe what the method is good for.
4. **Do not report the aggregate parity without (3)**, because on its own it invites the reading that the method is
   uniformly comparable, which it is not.

## Caveat

Only the 182 assays with structure enter this comparison, so the 35 fallback assays are absent from the win/loss tally and
would add a further 35 units of comparison on the two-block kernel, which is itself significantly worse than Kermut
(−0.0148). Including them would shift the tally against the method, and they are excluded here only because the structural
configuration does not apply to them.

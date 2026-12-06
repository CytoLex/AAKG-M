# Can the method be made cleaner or more impressive?

Two questions, two different answers. One is a genuine option, the other is not.

## Cleaning by pruning: measured, and it costs

The reasoning was sound. The distance block, the adapted projection and the pooled representation all measured neutral or
negative at the panel, so removing them should leave the same number with a simpler method — and because the distance and
adapt experiments both showed that lengthening the candidate list costs selection noise, shortening it should give some back.

**It does not.** Pruning from twenty-nine candidates to seven, holding only the components with established value:

| shard | full candidate set | pruned to seven | change |
|---|---:|---:|---:|
| 0 | 0.669381 | 0.660267 | **−0.0091** |
| 55 | 0.593577 | **0.607072** | **+0.0135** |
| 110 | 0.703110 | 0.696163 | **−0.0069** |
| 165 | 0.685369 | 0.676900 | **−0.0085** |
| mean | 0.662859 | 0.660101 | **−0.0028** |

**Three of four shards get worse and the net is −0.0028.**

## What that means, and it is more interesting than the pruning

The three blocks I removed are neutral **individually** and the method still needs them **collectively**: they enter the top-five
average as diverse candidates, and a candidate does not have to be better on its own to improve an average of five.

**So the long candidate list is not noise to be pruned — it is the diversity the averaging operates on.** That is the same
logic that made top-five averaging worth +0.0053 where single selection was worth +0.0004.

**And the exception is the same pattern as everywhere else in this work**: the one shard that improves is 55, the weakest, where
data is scarcest and where a shorter list of better-supported candidates wins. **Short list where data is thin, long list where
it is not — the sample-size axis again.**

## And expanding the large end is worse too

The pruning result left a clue: the seven-candidate version chose 2.83 blocks on average against 3.30, and its single-selection
score dropped as well as its averaged one. So the list length is not buying diversity in the abstract — it is buying the
ability to assemble larger block sets, and more blocks is better up to five.

That suggested the opposite repair: enumerate every subset of size two to five, forty candidates, putting the weight on the
large end where the selection wants to be. Two shards reported: **0.666506 against 0.669381** on shard 0, a loss of −0.0029,
and **0.677969 against 0.685369** on shard 165, a loss of −0.0074. The expanded list also stopped using the spatial term
entirely and dropped the main block 11% of the time, which is a sign the enumeration buried the useful candidates under
redundant ones.

**So three lists have now been measured:**

| candidate list | score |
|---|---:|
| pruned to 7 | 0.660101 (mean of four shards) |
| **the original ad hoc 29** | **0.662859 (mean of four shards)** |
| enumerated large subsets, 40 | −0.0029 and −0.0074 on the two shards reported |

**The hand-made list is the best of the three.** Neither a principled pruning nor a principled expansion beats it, which is
worth stating plainly: the candidate set was arrived at by adding blocks as they were measured, and it happens to sit at a
local optimum on this axis.

## So what can actually be done

**The method can be made cleaner editorially, and that is worth doing.** The current description is five blocks and a
twenty-nine-candidate selection; the honest three-sentence version is:

> A kernel-ridge predictor over per-residue sequence, evolutionary and structural information. Two things are chosen per assay
> by inner cross-validation — the ridge strength and which optional blocks to include — and the prediction averages the
> top five of those choices. Nothing is trained.

**What it cannot be is made more impressive without new results.** Every framing that would read as stronger — a learned
metric, an adapted backbone, a principled Bayesian weighting, a new kernel — was measured and is neutral or negative, and each
is recorded with its number. Adding one back as a story would be the fifth over-claim this project has had to withdraw.

## The one thing that would be genuinely impressive, and it is not cosmetic

**The failure record itself.** Ten additions measured, three established, two exactly zero, five neutral or negative, and one
coherent explanation that predicts which is which: at a few hundred labels per fold there is signal for a discrete choice and
none for an estimate. **That is a finding about this benchmark, not about this method**, and it is more valuable than another
point of score.

**A paper that says "here is what does not work here and why, measured"** is rarer and more useful than one that says "we are
0.006 ahead". **The cleaning that matters is making that argument crisp, not trimming the method.**

# The `fit → score` deliverable has a second recovery task I did not account for

I wrote in the convergence note that the engineering gap is "roughly one week of work, and it needs the feature-extraction
recipe — which is now recovered". **That estimate was wrong, and this is the correction.**

## What the deliverable actually needs, checked against what exists

| input | state |
|---|---|
| **ESM-C 600M weights** | **present**, 2.2 GB, `biohub_esmc_600m` |
| per-residue features | computed by an ESM-C forward pass — **the recipe is recovered** (final layer, shift −1) |
| structural block | inverse-folding distributions **present** for every assay |
| **MSA side block** | **only as precomputed `.pt` files**, 217 of them |
| raw MSA profiles | **135 files exist** — partial |
| `msa_side`, the function that builds the block | **no definition anywhere in the tree** |
| hhblits / jackhmmer | not installed |

**The ESM-C half is solved. The MSA half is not.** The side block is worth **+0.0123** to the score, and dropping it would
take the model to about 0.634 — **below the published leader's 0.657**. So it cannot simply be omitted to save the work.

## Why this matters for the timeline

**A model that can only score the 217 benchmark assays by reading a sealed side table does not meet the requirement.** The
policy is that the model scores mutants on a new assay, which means building the side block from a sequence at submission
time.

**That needs two things that do not exist here**: the raw profiles for every assay, and the function that turns a profile into
the eight statistics.

**One of them is cheap and one is not.** The schema string says exactly what the block is — `LLR,MSA8`, which is one
log-likelihood ratio plus eight statistics over a Henikoff profile at four window sizes with two statistics each — so the
recipe is describable. **Reimplementing it exactly, however, means guessing which two statistics from a family of plausible
ones, and the difference will show up as a score difference with no way to tell whether it is the statistics or genuine
measurement noise.**

**So the deliverable's second task is the same shape as the first was**: recover a featurisation whose producer is not in the
repository. **The first took four sessions and succeeded because a copy of the producing library turned out to be findable.**
There is no equivalent for the MSA code that I have found.

## Three ways forward, in order of cost

**① Implement the side block from the schema and the 135 raw profiles.** The 135 give a direct check: recompute their blocks
from their raw MSAs and compare against the stored `.pt`. If 135 assay blocks reproduce, the statistics are right and the
remaining 82 can be built from whatever MSA source the submission declares. **This is the only route that both recovers the
recipe and produces the deliverable**, and it is testable at every step.

**② Declare the MSA as a required input.** Some baselines take precomputed profiles. This is legitimate but needs stating
plainly, and it weakens the "runs on new inputs" claim.

**③ Ship without the side block and accept 0.634.** Fails the informativeness test against the leader and should not be done
without saying so.

**① is the recommendation**, and it comes with a measurement: **135 stored blocks to reproduce against.**

## What this does to the convergence decision

**The decision stands — converge and submit — but the engineering item is bigger than I said.** It is two recoveries and a
container, not one recovery and a container. **The paper deadline is unaffected**: none of this touches the paper, whose
evidence is already complete and already reproduces.

**The submission deadline is not stated in the policy**, so the honest move is to publish the paper on the existing evidence
and treat the ProteinGym PR as a follow-on that lands when the side block can be computed from a sequence. **Claiming a
one-week deliverable on a featurisation nobody has is exactly the kind of estimate this campaign has had to correct
repeatedly**, and the cost of being wrong is a PR that cannot run.

## The paper change made alongside this

The abstract now leads with the finding rather than the method:

> What a predictor may see matters and how it is adapted does not: per-residue rather than pooled reading is worth **+0.040**
> in an identical kernel and trains nothing, while nine mechanisms and three learned components up to ten million parameters
> return **−0.0016 to −0.064**. Six views of one frozen representation reach **0.663** against 0.657 for the published leader.

**Still 7 body pages.** The `0.692` fusion claim is out of the abstract; the single model at 0.663 is in.

**Not yet done**: the complete ledger as a table. It needs about a quarter page and the paper has no slack, so it should
replace prose in §4.4 rather than be added — and that is an editing decision worth making deliberately rather than late.

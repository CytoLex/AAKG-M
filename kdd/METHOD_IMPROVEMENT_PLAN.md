# How to improve the method: four moves, ordered by measured evidence

Everything below is grounded in a number this project has produced, not in what would be nice to be true.

## Move 1 — use three candidates, not five, and average their kernels before fitting

The kernel-averaging run produced a comparison nobody expected:

| configuration | score |
|---|---:|
| **`kavg_joint`** (kernel average, one solve) | **0.659585** |
| **`top3_avg`** (prediction average of three) | **0.659549** |
| `allcand_avg` | 0.658738 |
| **`top5_avg`** (what the paper reports) | **0.658466** |
| `selected` (one configuration) | 0.654659 |

**The reported top-five is the worst of the three averaging choices tested.** Three candidates beat five by $0.0011$, and the joint
kernel fit --- **one fitted read-out** --- matches the best of them.

**So the immediate improvement is free**: average the top **three** kernels and fit once. It is better than the current method on the
score, and it removes the ensemble objection, because one read-out is fitted.

**What is being measured now**: the joint fit over the top *three* kernels, which combines both of the best individual components. It
has not been run before.

**The honest caveat**: these numbers come from the five-candidate candidate set, not the twenty-nine. The ordering among `top3`,
`top5`, `allcand` and `kavg` is internally consistent --- same folds, same runs --- but the level is not the paper's level, and the
ordering must be re-checked on the full set before the paper adopts it.

## Move 2 — put the cross-assay projection into the joint kernel, not into the selection

This is the largest measured gain available anywhere in the project: **$+0.0071$ over the method's own blocks on 208 assays**, with a
readout that generalises to unseen assays at Spearman $0.34$ to $0.44$.

It is also the only learned component that has ever paid. **And it currently does nothing for the paper**, because it was offered to
the per-assay selection and the selection could not identify it ($-0.0006$).

**Kernel averaging is the fix for that.** The selection failed because it had to *choose* between the projection and the other blocks
from an inner split over a few hundred variants. **If the projection's kernel is averaged in with a fixed weight instead of being
selected, the choice disappears:**

$$k_{\text{final}} = (1-\beta)\, \bar{k}_{\text{selected}} + \beta\, k_{\psi}$$

**one solve, one read-out, and the trained component is guaranteed to contribute.** That converts a component that measures $+0.0071$
and delivers nothing into one that delivers.

**$\beta$ must be fixed, not learned** --- by the project's own finding, a learned $\beta$ is the kind of parameter a few hundred
labels cannot support. A small grid over fixed values, chosen on the panel, is the honest version.

## Move 3 — stop trying to make estimation work, and spend the effort on representation

The budget experiment settles where the leverage is not. Holding the kernel fixed, weight adaptation costs between $-0.0001$ and
$-0.0018$ at every budget, and **the loss shrinks from 128 labels to the full fold by 76%, 76% and 59% at $d=1,2,4$** --- so it is a
label-budget effect --- **but it never turns positive inside the range measured**, up to roughly six thousand labels per fold.

**Meanwhile representation and kernel construction carry the large effects**: per-residue rather than pooled is $+0.040$, deleting two
identity terms is $+0.013$, the structural block is $+0.0122$.

**A factor of three separates those two categories.** No amount of tuning within a fixed kernel will reach the representation effect,
and the paper now has the controlled experiment showing why.

## Move 4 — the three genuinely open questions, in the reviewer's order

| question | why it matters | cost |
|---|---|---|
| Is the **granularity effect** ($+0.040$) independent of the backbone? The per-residue block is ESM-C and the pooled block is ESM-2, so the comparison changes two things | it is the largest single number in the paper and its attribution is unverified | moderate — needs one same-backbone run |
| What does **geometry versus weight learning** contribute, in a matched $2\times2$ (joint distance kernel vs additive kernel, fixed vs learned weights)? | the $0.037$ block-splitting cost and the $10^{-3}$ adaptation costs are not comparable as they stand | moderate |
| Can the **cross-assay projection** deliver inside a complete single read-out? | it is the only path to a method contribution rather than a measurement contribution | the move-2 experiment |

**Everything else on the reviewer's list is analysis of predictions that already exist** --- site-level decomposition, matched
shortlist comparison across Kermut and the variants, compute costs. Those need no new training and should be done because they are
cheap, not because they are first.

## What I would not do

**Do not keep adding adaptation mechanisms.** Nine have been measured, the budget experiment explains why they fail, and the summary
statistic is monotone in the wrong direction: more freedom is worse at every budget. **A tenth mechanism is the least likely thing in
this project to work.**

**Do not learn $\beta$ in move 2.** The same experiment that explains why weights fail applies to any continuous mixing coefficient
estimated from a few hundred labels.

**Do not report the move-1 gain before it is measured on the full candidate set.** The restricted-set ordering needs confirming, and
the paper already carries two numbers that had to be withdrawn for exactly this reason.

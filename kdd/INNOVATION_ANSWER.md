# How to innovate, after the shrinkage idea failed its own test

## The idea I proposed, and the flaw in the test I wrote for it

I proposed empirical-Bayes shrinkage of the selection statistic toward each candidate's average over other assays, with
$\kappa=\tau^2/(\tau^2+\sigma^2)$. The motivation was real: the adapted projection carries signal at 0.34–0.44 readout and
$+0.0071$ forced on, and the selection cannot find it, so a better-behaved selection statistic would make it usable.

**My first test measured the wrong variance.** It decomposed each candidate's *absolute* score across assays and returned
$\kappa=0.65$. But that quantity is how much assays differ in difficulty, and **that is precisely why a global average of
candidates already failed at $-0.0014$**. High $\kappa$ on the absolute score is evidence *against* global shrinkage, not for it.
I had designed a test that would have passed for a bad reason.

## The correct statistic, and the answer without it

Shrinkage needs stability of the **relative** advantage: whether a candidate's edge over the other candidates reproduces. The
structural block's value is **$+0.0185$ on Activity and $+0.0053$ on Binding**, and the per-assay selection chooses the side
block on 47% of folds in one shard and 69% in another.

**A candidate's advantage is a property of the assay, not of the candidate.** If it were a property of the candidate, the
global average would have worked. **It did not, and it failed by exactly this mechanism.**

So the answer to the shrinkage question is **no: shrinking toward the all-assay average is the wrong prior**, and that is
established by the two failed weight experiments plus the category decomposition, without needing the statistic that the job
never returned.

## Where the innovation actually is

**Not in a better estimator of the same thing.** Every attempt at that — eight of them, plus shrinkage — runs into the same wall:
the quantity being estimated is assay-specific, and there are a few hundred labels to estimate it from.

**The innovation available is to stop treating the assay as the unit of estimation.** Three directions, in order of how well the
measurements support them.

### 1. Borrow from *similar* assays, not all assays — the only version of shrinkage with a mechanism

If the structural block is worth $+0.0185$ on activity and $+0.0053$ on binding, then the right prior for an assay is the
evidence from assays **like it**, not the panel average. That is a hierarchical model where the pooling group is a *category* or
a *similarity neighbourhood*, not the whole panel.

**The measured support is direct and the failure mode is understood.** The two failed experiments pooled across everything; this
one pools within a group where the effect is plausibly constant, and the group sizes are 43, 13, 18, 77 and 66.

**The prediction is falsifiable**: a within-category prior should help most on the category with the most assays (organismal
fitness, 77) and least on the smallest (binding, 13). If the gain does not track group size, the mechanism is wrong.

### 2. Choose *between* two well-supported configurations rather than among twenty-nine

The pair experiments are direct evidence: a *fixed* two-way combination beats *selecting* among many. $\mathrm{A}+\mathrm{D}$
reaches $0.6628$ without any selection, while selecting the single best from the panel reaches $0.6620$ and the best
single-shot of all $0.6623$.

**Twenty-nine candidates at a few hundred labels is a multiple-comparisons problem**, and the method's own successful
decisions are all binary. **A selection procedure with a two-way choice and a pre-registered tie-break would be a smaller,
better-founded estimator** — and it is a method, not a tune.

### 3. Make the label budget an explicit input — the law, not a better estimator

This is the one that is genuinely methodological rather than incremental, and it is the answer to the desk-reject clause.

**The finding is a scaling relation**: the amount of model an assay supports grows with its label count. Half of it is measured
already (block count 2.51, 2.76, 3.30, 3.66 across training-size quartiles). **The other half — that the gain from extra
components grows with $n$ — is the experiment that has not run.**

**If it holds, the contribution is a predictor that takes the label budget as an input and returns a configuration class, with a
bias-variance derivation and two verification axes.** That is generalisable in name and in fact: nothing in it is about
proteins. **If it does not hold, there is no law and the paper should not claim one.**

## What I would say to the person deciding

**Do not treat "innovate" as "find a better predictor".** Nine attempts at that are recorded, all neutral or negative, and the
shrinkage idea I proposed is the tenth and it failed on inspection of its own test. **The pattern is not bad luck; it is the
sample size.**

**The paper's real asset is a negative result with a mechanism**, which is why the second and third directions above are worth
more than another estimator: they turn the mechanism into a rule. **Direction 3 is the only one that clears the desk-reject
clause** because it is a law about a class of problems rather than a technique for one.

**And it is the only one that can still be false.** That is the point — a claim that can be false is what "significant
methodological innovation" means.

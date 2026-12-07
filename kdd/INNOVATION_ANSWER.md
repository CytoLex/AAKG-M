# How to innovate: turn the slogan into a law with a constant

The question is the right one, because the desk-reject clause rejects *application without innovation*, and this project has
already established that adding mechanisms is not available: eleven were measured and every one is neutral or negative.

**So the innovation cannot be a new predictor. It has to be a new instrument — and the instrument is already half-built, sitting
in the paper as a sentence instead of as a measurement.**

## The sentence that should be a law

What the paper currently says:

> At a few hundred to a few thousand labels per fold there is signal to make a *discrete* choice and none to estimate a
> *continuous* quantity.

**That is a claim about supervision capacity, and it is the most general thing in the paper.** It says which machinery a
scientific machine-learning task can support, from its sample size alone — and it would transfer to any per-task supervised
model, not just protein fitness.

**As written it is evidenced by one weak test:** eleven mechanisms happened to be monotone in how many parameters each estimates.
**Monotone across eleven different designs is not a law**, because those designs differ in a dozen ways at once — the loss, the
optimiser, the feature, the estimator. **A reviewer is right to read it as a post-hoc story.**

## The experiment that makes it a law

**One mechanism. One variable. Nothing else changes.**

Take the block-weight estimator — the one that is known to be neutral-to-negative — and vary only **how many weights are
estimated from the fold**: K = 1 (nothing is estimated), 2, 4, 8, 16. Everything else is held fixed: same representation, same
kernel, same side block, same ridge, same folds, same inner-CV procedure.

**Three predictions, each of which can fail:**

1. **K = 1 is safe.** No weight is estimated, so nothing is lost.
2. **Harm grows with K.** Each additional estimated weight costs score.
3. **The growth steepens where the fold is small.** This is what makes it a law about *supervision* rather than a list of
   failures — and it is the prediction the current paper cannot make, because it has never recorded per-assay label counts
   against per-assay harm.

**If 1–3 hold, the paper has a dose-response curve with a threshold**, and the honest claim becomes: *the number of continuous
quantities a fold can support scales with its label count, and here is the constant.* **That is methodological innovation with
generalisability, which is exactly what the clause asks for and what the paper currently lacks.**

**If they do not hold, the explanation in the paper is wrong and should be replaced before submission.** Either outcome is worth
more than the current sentence.

## Why this is the right innovation, and not a thirteenth mechanism

**It is not a mechanism added to compete.** It is a **measurement design** — a controlled grid in which the only variable is the
quantity whose effect is being claimed. **The paper's problem is not that it lacks a component; it is that its central claim is
under-measured.** This fixes that.

**And it uses what the project already has**: the per-assay pipeline, the official aggregation, the panel, and the known failure
of the weight estimator. **No new data, no new model, one experiment.**

## The three other places innovation could come from, ranked

### The oracle bound as a decision procedure

The bound already answers *can any weighting of a fixed pool pay* before anything is built. **What makes it a method rather
than an observation is a name, a proposition, and an interval procedure** — under a fixed pool and Spearman, the best achievable
score from per-assay reweighting is the per-assay oracle, estimable by a paired bootstrap. **Five lines; it changes which
section a reviewer reads the paper as.**

### Disagreement as a predictor of marginal value

Already measured at **r = +0.786**, with a shuffled control at zero. **A predictor of whether a new expert will help, validated
leave-one-expert-out, is an instrument** — and the paper currently reports it as a correlation rather than as the tool it is.

### The forced-versus-selected gap as a general evaluation result

A component gains **+0.0071** when forced on and **−0.0006** when offered to the per-assay selection. Measured three times.
**Forced-on ablation overstates what a component contributes under model selection** — a statement about evaluation
methodology, transferable to any setting with per-task selection, and not about proteins at all.

## The reframe that carries all of it

**Instrument first, predictor as its demonstration.**

> We introduce a measurement protocol that decides, before a model is built, which lever can pay on a supervised
> scientific task — a per-assay oracle that bounds what any weighting of a fixed pool can capture, a dose-response law for how
> many continuous quantities a fold can support, and a control that shows forced-on ablation overstates a component's value
> under selection. Applied to protein fitness it shows that the field's two habits are worth less than they look and that the
> productive axis is representation; the predictor it prescribes reaches parity with the best published single model.

**That paragraph is not spin.** It is a more accurate description of what exists than "a two-equation construction that
reproduces the baseline", which is what the draft says today — and which reads, to a screening reviewer, as a confession.

## What innovation must not mean here

**Not a new kernel**, since it would be Kermut's with a different name and reviewers know Kermut.
**Not a new mechanism**, since eleven have been measured and all are neutral or negative.
**Not a bigger number**, since the interval contains zero and one overclaim forfeits the paper's only defence.

**The defence is that the negative results are exhaustive and the instrument is real.** The dose-response is what makes the
second half of that true.

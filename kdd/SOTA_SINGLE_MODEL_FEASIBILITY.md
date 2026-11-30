# Can distillation plus one more idea produce a SOTA single model?

The question, prompted by arXiv:2611.34397 (Uni-MOPD) and by ProteinGym's "no straight-forward ensembles" clause.

## What Uni-MOPD actually establishes

The paper integrates separately trained domain specialists into **one** model. Its finding is not the distillation
recipe but the starting point:

> "the starting point matters more than subsequent training choices: before any training, the uniform merge already
> matches the score that the base model reaches after 200 MOPD updates"

Their student is initialised by **averaging the specialists' weights** — possible because every specialist is a
fine-tune of the same base model. Then a short on-policy distillation with reverse KL refines it.

**The mechanism does not transfer to us.** Our four components are a composite-kernel Gaussian process (Kermut), a
structural expert, a site-wise expert and a small MLP over frozen ESM embeddings. There is no shared parameterisation
to average. Uniform merge is unavailable.

**The principle does transfer, and it names exactly what is wrong with our current recipe.** Our expert is trained from
random initialisation with distillation at α = 0.9 — that is the "refining the distillation procedure" pattern Uni-MOPD
argues against, and it is why our expert ended up 90% a recombination of Kermut and AMK.

## The decisive arithmetic first

A student distilled from a pool cannot exceed the pool's information. Our pool reaches **0.692**; the oracle bound over
it adds **+0.0051**, i.e. its own ceiling is about **0.697**. AutoScientists reports **0.700**.

**So distillation from our four experts cannot get there, however it is done.** Any route to 0.700 has to put
information into the model that the pool does not already contain. Distillation is a refinement step, not the source.

That said, the gap is smaller than it looks. Our pool is already **+0.035 over Kermut**, and AutoScientists' entire
improvement over Kermut is **+0.043**. Their gain and our headroom are the same order, which means a model that combines
*our pool's information* with *their kind of features* plausibly lands above 0.700.

## What is available to build with

Checked on the cluster:

| source | status |
|---|---|
| ESM-650 per-residue layers L20/L30/L33, ±4 and ±8 neighbourhoods | available, used |
| **structure probabilities** (q, xyz) for all 217 assays | **available, unused in the shipped expert** |
| D, Kermut, Kseq, AMK per-mutant predictions | available, in the bundle |
| other published baselines' per-mutant predictions | **not stored**; ProteinGym publishes them from v1.2 onward, so downloadable |
| rank-warped targets | implemented and measured, **+0.014** |
| unused local statistics + assay context | measured, **+0.027** |

## The recipe I would build

It follows Uni-MOPD's structure — strong start, short refinement, one model — with our own fillings:

**Stage 1, strong start (their "merge").** We cannot average weights, so we average *targets*: train the student to
reproduce the pool blend directly. The student is now a single model sitting at the pool's level, around 0.69, before
any refinement. This is the analogue of their training-free merge and it is where most of the score comes from.

**Stage 2, short refinement (their "MOPD").** Fine-tune on the measured target with
- **rank-warped targets** (+0.014 measured on our pipeline),
- **rank-oriented model selection** rather than a fixed 30 epochs — our training currently has no validation split at
  all, which is the single cheapest unclaimed gain,
- **structure features** and, if downloadable, **other baselines' scores as input features** (this is AutoScientists'
  "expanded zero-shot features", the largest of their components),
- a light teacher term rather than α = 0.9, so the student can use its own features to correct the teacher.

**Stage 3, the contribution that is ours.** Select which features enter by **measured marginal value subject to a
competence floor**, not by diversity. AutoScientists uses greedy diversity-based selection; our §4.4 establishes
marginal value as the better criterion, with noise, shuffle and negate controls at zero. That is a defensible
"contributes something the field can learn from" claim, and it is the paper's own result rather than a borrowed one.

**The artifact is one model at inference.** No weighted average of four predictors. That satisfies the clause in letter
and in spirit.

## Is it likely to clear 0.700?

Honest estimate: **plausible but not assured.**

- Stage 1 alone lands at the pool, ≈ 0.69.
- Rank warping measured +0.014 on a weaker base; on a strong base the gain should be smaller.
- The extra features measured +0.027 on a weak base; on the pool's level the gain will again be smaller, but the pool
  already contains Kermut and AMK, so the marginal information from *other* baselines is what matters and is untested.
- The single biggest unknown is whether structure features plus other baselines' scores carry enough that the pool
  lacks. AutoScientists' +0.043 came mostly from warping and rank-oriented selection, which suggests the ceiling for
  feature work is modest and the selection procedure matters more.

**A realistic band is 0.70–0.72 if the downloads work out, and 0.69–0.70 if they do not.**

## What it would cost

1. Download the published baseline prediction files (network is available in the GPU workspace).
2. Build the feature bank and the stage-1 target from the existing bundle — mostly plumbing, the pieces exist.
3. Three or four training sweeps, each minutes on precomputed features.
4. Model card, Dockerfile, `evedesign` model class for `proteingym-models`.

That is one to two weeks of work, and the outcome is a legitimate single-model submission with a contribution statement
that is ours.

## The thing to decide before starting

**This is a different paper's worth of method work.** The current manuscript is a measurement paper whose four
contributions do not include a SOTA model, and §4 would need rewriting to claim one honestly. If the goal is a
ProteinGym entry, build it as a separate artifact and cite the paper for the selection criterion; if the goal is the
IJCAI submission in six weeks, the entry is a distraction.

There is one piece of the recipe that helps the paper either way and is nearly free: **rank-oriented model selection**.
The current training runs 30 fixed epochs per fold with no validation split, which means the shipped expert was never
selected on the metric the paper reports. Fixing that is a small change to an existing script and a defensible
improvement to §4 regardless of whether any submission happens.

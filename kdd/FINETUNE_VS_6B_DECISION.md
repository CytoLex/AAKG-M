# Should ESM-C be fine-tuned, post-trained or contrastively trained, now that the method is at 0.663?

**The direct answer: not now, and the experiment already running decides it.** The 6B extraction and any fine-tuning scheme are
two answers to the same question — *does a more task-adapted representation help this model* — and one of them is finished
while the other has not started.

## What the evidence says about each proposal

**Per-assay LoRA adapters: already measured by proxy, and it failed.** §4.2 of the paper records that a 12,800-dimensional
head trained on a few thousand variants per assay **"overfits before it learns"**, and needed distillation worth +0.114 to
work at all. A 600M-parameter adapter faces the same data regime with 47,000 times the parameters. **This is not untested; a
much smaller version of it was tested and failed.**

**Contrastive learning: the idea has already been tried in this model, at adapter scale.** Learning a fitness-relevant geometry
from variant pairs is what the context-conditioned transform was — and it returned **−0.0016, negative in every
configuration**, and got *worse* when given more capacity. Contrastive training on a 600M backbone is that same idea with more
parameters.

**Cross-assay post-training: the precondition was measured and it is weak.** A linear probe fitted on other assays and applied
blind reached **0.307** against the per-assay kernel's **0.624**, and using it as a prior cost **−0.008**. Widening the probe
from 256 to 2,048 dimensions made both worse (**0.262**, **−0.013**). **The linearly accessible transferable channel is weak,
low-rank, and non-additive.**

## The decision rule, stated before the result

**The 6B comparison now running is the cheaper and more informative version of the same bet.** It changes what the model can
see, requires no training infrastructure, no leakage control, and no new contribution claim — it is the same method with a
larger backbone.

| if the 6B result is… | then fine-tuning… |
|---|---|
| **clearly positive** | has a much higher bar: it would need to beat a free representation upgrade, and the campaign's learned components are all negative |
| **flat or negative** | is **falsified in advance**, because "more capacity in the representation" would already have failed without the training machinery, and adding training to a failed capacity hypothesis does not fix it |

**Either way, the 6B result should arrive first.** Running a fine-tuning campaign before knowing it is spending GPU-days on the
half of the question that the campaign has the worse record on.

## When fine-tuning would become worth it

One condition, and it is specific: **if the 6B representation improves the model, that establishes a dose-response between
backbone scale and score.** A fine-tuning attempt would then be testing whether *task adaptation* buys more than *scale* — a
well-posed question with a clear comparison.

If the 6B does not improve the model, the dose-response fails and fine-tuning is testing a hypothesis the data has already
rejected.

## What must be true before any fine-tuned experiment is run

1. **The target assay's folds are fully held out** from cross-assay training. This campaign has already found one leakage path
   of exactly this kind — an OOF teacher carrying a fold's labels through another fold's prediction — and a fine-tuning run
   would have a hundred ways to repeat it.
2. **The ridge and the length scale are re-selected per fold**, because a changed representation changes both.
3. **The comparison is against the current best model at its own best settings**, not against a stale number.
4. **There is a contribution story that is not "we fine-tuned it".** FSFP already combines low-rank fine-tuning with ranking
   losses and meta-learning; VESM already co-distils several PLMs into one; PLM-RankReg already uses frozen PLM plus ranking
   heads. **A method paper needs a reason beyond the recipe.**

## The honest bottom line

**At 0.663 the method's bottleneck is not adaptation, it is information — and the campaign has now measured that four
different ways**: the learned metric is negative, the cross-assay channel is weak and non-additive, extra information blocks
are negative, and only representation choices and information sources have ever helped (+0.040 for per-residue, +0.0069 for
the structural block).

**Fine-tuning is the fifth attempt at adaptation.** The first four are on record as negative. The result of the fifth cannot be
predicted from those, but it should not be run before the representation question is settled.

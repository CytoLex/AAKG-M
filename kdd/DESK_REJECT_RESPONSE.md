# Answering the desk-reject clause: what would actually satisfy it

The clause: *"primarily demonstrates the application of existing AI tools to scientific scenarios without significant
methodological innovation or generalisability."*

## Why the risk is real and why reframing does not fix it

Every ingredient of the model is standard: kernel ridge regression, frozen protein-language-model embeddings, MSA profiles,
structure-conditioned distributions. **The model contributes nothing methodological.** What is new is an empirical finding about
**what a supervised scientific regression task with a few hundred labels can and cannot support.**

That finding is methodological in content but **qualitative in form**, and a qualitative finding is easy to read as a set of
negative experiments on an application. **No amount of positioning changes that; only making the finding quantitative does.**

## The fix: make the finding a law rather than an observation

The current statement is: *at a few hundred labels per fold there is signal to make a discrete choice and none to estimate a
continuous quantity.*

**That is a claim about a scaling relation, and scaling relations can be measured.** The mechanism is bias-variance: a component
that estimates $k$ parameters on $n$ labels helps only if the bias it removes exceeds the variance it introduces, and for a linear
readout that variance scales as $k/n$. So:

> **The largest useful $k$ grows with $n$, and the gain from adding components grows with $n$.**

**This is falsifiable, and the data to test it already exist.** We have observed one half of it: as the training-set size rises
across quartiles, the per-assay selection chooses more blocks (2.51, 2.76, 3.30, 3.66). **What is missing is the second half —
that the *gain* grows with $n$ — and that is what the running experiment measures.**

## The experiment, in two parts

**Between assays**: regress the gain from the structural and second-sequence blocks onto the fold's training-set size, across the
panel. Prediction under the law: positive slope. Under "these blocks are just noisy": no slope.

**Within assays**: truncate the training labels to 25, 50 and 100 per cent, holding the assay and the fold structure fixed, and
measure the same gain. **This is the stronger test** — the assay's own conditions are constant, so any change in the gain is
attributable to $n$ alone.

**If both show the predicted growth, the paper's contribution becomes a measured scaling law with a bias-variance derivation and
two independent verifications.** That is methodological, it is generalisable beyond protein fitness by construction — the
mechanism names no biology — and a desk-reject on "application of existing tools" no longer applies.

**If neither shows it, the paper should not claim the law**, and the honest repair is weaker: the finding stays as a measured set
of negatives, and the paper's route is the main track rather than this special track.

## The three supporting moves

**1. Name the object as an AI methodology question.** Not "a predictor for protein fitness" but **"when do learned components pay
in small-label scientific regression"**, with protein fitness as the test bed. The abstract already gestures at this; the title
and the first sentence of the introduction must not read as an application.

**2. Report the law's transferability test wherever it is cheapest.** The cleanest is a second supervised scientific regression
task with small labels. If none is available inside the deadline, **the within-assay truncation curve is a transferability
argument of a weaker kind** — the prediction is fixed before the measurement, which is what makes it a law rather than a
description.

**3. Keep the negative results where they are.** They are the evidence for the law, not a confession. **A reviewer reading eight
failed mechanisms with a monotone-in-capacity pattern and one derivation that predicts the pattern is reading a methodology
paper.** A reviewer reading eight failures without the derivation is reading an application paper with bad news.

## What must not be done

- **Do not add "methodological novelty" language without adding methodological content.** The clause is about what the paper
  contains.
- **Do not claim the law until the second half is measured.** Half a scaling relation is a description.
- **Do not present the zero-parameter property as the innovation.** "Trains nothing" is architecturally interesting and it is why
  the parity is surprising, but it is not methodological innovation — the method is textbook. **The innovation claim has to be the
  law.**

## The residual risk, stated honestly

**A reviewer can still say the law is measured on one benchmark.** That is true. The counter is that the derivation names no
biology and the prediction was made before the measurement, which is the standard for an empirical scaling law — and it is a
better position than any reframing of an application paper can reach.

**The single-paragraph version for the cover letter:**

> The paper's contribution is not the predictor, which is textbook, but a measured scaling relation: components that estimate a
> few parameters help when the label count supports them and stop helping when it does not, monotone in the number of parameters
> each must estimate, derived from a bias-variance argument and verified both across assays and within assays by truncating the
> labels. The predictor exists to test it, and reaching the published baseline with no training is the test's consequence.

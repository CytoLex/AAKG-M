# Corrections after external review 3, 2026-11-30

Four findings, all verified against the repository, all against my previous analysis. Three change what the project
should do next and one is a defect in the manuscript.

## 1. AMK is our own method. The "average of two published models" analysis was wrong

`data/README.md` lists the expert columns with their provenance:

> `AMK` ... produced by **assay-adaptive mixed structure kernel**, from `cytolex-kernel-full217` /
> `cytolex-kernel-readout`

and the repository README calls it "**AMK (our structural expert)**". Those are our own upstream project directories,
not someone else's published model.

Its standalone score is **0.6611**, which is the best of any single expert and **above Kermut's 0.657**.

I previously expanded the fusion as `≈ 0.48·Kermut + 0.50·AMK` and concluded "most of the headline is an average of two
published models". With AMK being ours, **60% of the fusion weight is our own two components** and the conclusion
reverses. The right question is not whether the model is an ensemble of others, but **what AMK adds over Kermut and
what X adds over both** — answerable from assets we have.

The algebraic expansion was additionally invalid on its own terms: α = 0.9 is a loss coefficient, the teacher is
re-standardised (`t = z(0.4·Kermut_z + 0.5·AMK_z)`), the student also sees true labels, and a student fitted toward a
teacher is not equal to it. Verified in `expert/esm_mut_head.py`, line 62.

## 2. The 0.697 ceiling does not follow

I wrote that the pool's oracle ceiling is about 0.697 and that therefore distillation or recombination cannot reach
0.700. The derivation mixed two things:

- **+0.0051** is the allocation gain of a **three-expert pool over 182 assays** (constant 0.6830, oracle 0.6881);
- **0.692** is the shipped fusion over **217 assays**.

Adding them crosses pools, panels and model definitions. Worse, the oracle is the best point of a **0.1-step
non-negative simplex grid**: that is the optimum of a small finite search, not a bound on the task's learnable
information, and it does not cover variant-conditioned prediction, nonlinear heads, or training directly on raw
features.

What the measurement supports is narrower and still useful: **within this pool and this fusion family, adjusting
constant per-assay weights buys little.** It does not establish a ceiling, and nothing measured rules out a better
predictor. The "+0.0176 needed for 0.700" figure likewise came from a 173-assay panel and should not be compared with
217-assay numbers.

## 3. The abstract still carried the pre-revision numbers

The abstract said **0.694** and **24.7%** while the body had 0.692 and 24.1%. Fixed in `make_tex.py`; the built
abstract now matches the body.

This is the same class of error as earlier rounds — a number updated in one place and not the other — and it survived
because the check every round was against the body, not against the abstract.

## 4. The submission bar is not a score threshold

Official policy: submissions are judged on "usability and novelty, not on score alone". A score above 0.700 is a
*competitive* goal, not an *eligibility* condition. I conflated the two repeatedly, including in the worklist where
0.700 was treated as the gate.

Eligibility needs: a substantive method contribution, a working end-to-end implementation on new inputs, offline
containerised execution, small reviewable weights or a seeded recipe, a complete model card, and consistent licence and
attribution.

## What changes in the plan

**Priority order, revised:**

1. **Establish what AMK is and what it adds.** Full name, source and original implementation; which kernels, features
   and fitting procedure it uses; what the "assay-adaptive" part adapts; and what it buys over Kermut on the same
   panel. This is the shortest route to a submittable method because it is a method we already own and that already
   beats the published leader.
2. **Make the deliverable a real algorithm, not a recombination.** The current `compute_fitness.py` reads cached
   predictions and combines them; the new model library wants `fit(system, training data) → score(new instances)`.
   That is the substantive engineering gap.
3. **Then** decide whether distillation, rank training or extra structure gets added, as controlled components on the
   full 217-assay protocol, not as summed expectations.

**Claims to withdraw or correct in the paper and in any document already shared:**

| claim | status |
|---|---|
| "the predictor is nearly an average of two published models" | **withdrawn**, AMK is ours |
| "the pool ceiling is ~0.697 so 0.700 is unreachable" | **withdrawn**, panel mixing and grid-oracle misuse |
| "0.700 is the inclusion threshold" | **withdrawn**, eligibility is conditional on contribution |
| abstract numbers 0.694 / 24.7% | **fixed**, now 0.692 / 24.1% |

## What I should have done differently

Each of these errors came from treating a number or a label as established because an earlier step had produced it:
the panel a figure came from, the provenance of a cached column, the difference between a search optimum and a bound,
and the difference between "no score gain" and "no contribution". The repository had the answer to the AMK question the
whole time, in a README line I read early and did not act on.

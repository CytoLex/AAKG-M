# Restructuring the paper around the single model

## What the decision changes, stated plainly first

| | current paper | after the switch |
|---|---|---|
| headline | fusion **0.692** (0.694 in the paper's protocol) | single model **0.663235** |
| baseline | Kermut 0.657 | Kermut 0.657 |
| lead | **+0.035** | **+0.006206**, interval [−0.0058, +0.0144] |
| significance | outside the interval | **includes zero** |
| contribution type | a measured phenomenon (fusion buys little beyond complementarity) | a method (a closed-form predictor that trains nothing) |
| novelty for a venue | measurement study | method, which is what the user is choosing |

**The trade is explicit**: the method is the right thing to claim innovation on, and the score that supports it is parity rather
than a lead. **A paper whose only claim is "+0.006 with an interval that includes zero" is weak. A paper whose claim is "a
predictor that trains nothing reaches the published baseline, and here is what that teaches about this benchmark" is not.**

**The second sentence is only available if the failures stay in the paper.** They are not padding — they are the argument.

## The new title

**Working title: "What a Few Hundred Labels Can Support: Selection Over Estimation in Protein Fitness Prediction"**

Alternatives, in order of how well they carry the finding:
- *Deciding, Not Estimating: A Closed-Form Protein Fitness Predictor* — clean, but "closed-form" is the wrong emphasis
- *A Zero-Parameter Protein Fitness Predictor Reaches the Published Baseline* — leads with the number, which is the parity
- keep the "what X can and cannot" shape: *What a Few Hundred Labels Can and Cannot Buy in Protein Fitness Prediction*

**Recommend the third**: it keeps the epistemic register the current draft earned, and it is honest about the number being a
parity.

## Section plan

**Introduction.** The published baseline is a composite-kernel GP fitted by marginal likelihood. Question: at a few hundred
labelled variants per assay, how much of that is achievable with **no training at all**? Answer: all of it that the measurement
can resolve. Then the twist: **eleven attempts to add a learned component were measured, and the three that worked were
decisions, not estimates.**

**Method.** Four information blocks, two inner-CV decisions, one closed-form solve, top-five averaging. **Three sentences of
prose and one equation**, which is itself the point.

**The ablation ladder.** Every clause a row, including the two rows that are exactly zero.

**The failure record.** Eight borrowed mechanisms, all neutral or negative, with the explanation and the *reason* the
explanation holds: the adapted projection — the one mechanism estimated outside the folds from 500,000 labels — is the only one
that helped, and it still could not be **selected**.

**Robustness.** Criterion-invariance (held-out CV and marginal likelihood both give 0.663), seed-stability (spread 0.0013),
and the interval width being assay heterogeneity rather than estimation noise.

**Where it wins and loses.** 134 assays to 83, two of three split schemes, three of five categories, the entire deficit in
Activity and contiguous.

**What carries over from the current draft, and what does not.**

| section | keep? |
|---|---|
| competence floor vs the training pool | **keep** — it is about the data, not the fusion |
| top-of-list recall and lift | **re-run for the single model**; the current numbers are the fusion's |
| the three-number protocol | **keep** — oracle / estimability / shrinkage is a transferable measurement tool |
| disagreement correlation (r = +0.786) | **drop or demote** — it is about expert pools, and the paper no longer has one |
| allocation versus complementarity | **drop** — it is the fusion story |
| the category and scheme decomposition | **keep** — it is the single model's |
| the ensemble-expansion discussion | **drop** — the paper no longer ships a fusion |

**Dropping the fusion sections frees the space the failure record needs.** That is the structural reason this restructure is
affordable: the parts that go are the parts that needed the fusion.

## What must be re-run before the paper is true

1. **Top-of-list recall and lift for the single model.** Every deployment claim in the current draft is the fusion's: 0.115 /
   0.241 / 0.346 recall, 11.5x / 4.82x / 3.46x lift, 7.7x stability against 3.4x activity. **These cannot be carried over** —
   the paper would be claiming the single model's deployment profile without measuring it.
2. **The category residual analysis**, if it is kept.
3. **The competence-floor measurement**, if it was computed on the fusion's predictions.

**Until (1) is run, the paper has a method section and no deployment section.** That is the first task.

## What the paper must not say

- **"Outperforms Kermut."** +0.006206 with [−0.0058, +0.0144]. The correct phrase is a reproducible lead.
- **Anything about being first.** AutoScientists reports 0.700 and this project's own fusion reached 0.694; the paper's scope
  paragraph must say so, and that the claim is scoped to predictors that train nothing.
- **That the averaging is not an ensemble** without disclosing the single-configuration 0.655548 beside it.

## The honest assessment of the decision

**The user's reasoning is right on the venue question**: a method paper needs a method, and the fusion is a combination rather
than one. **And it is right that the fusion cannot carry the single model's innovation** — the fusion's contribution is the
measurement, and the single model's is the design.

**What the switch costs is the lead.** The paper goes from +0.035 to +0.006 with an interval that includes zero. **That is a real
loss of strength, and no framing recovers it.** What recovers the paper is the failure record: eleven measured additions, three
established, two exactly zero, six neutral or negative, one explanation that predicts which is which.

**A paper that says "here is what does not work here, measured, and here is why" is rarer than one that says "we are ahead".**
The restructure should be executed on that basis and no other.

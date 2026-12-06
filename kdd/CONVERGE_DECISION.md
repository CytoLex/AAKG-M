# Converge, and take it to both venues — with one honest gap for each

**Yes. The method has converged.** Not because it reached a target, but because the map of what does not work is now complete,
and the remaining open question is about information rather than method.

## Why converged, not just stopped

| what was tried | outcome |
|---|---|
| every learned component: adapter, probe, contrastive projection, adapted block | **all negative**, −0.0006 to −0.064 |
| extra information blocks: pooled view, geometry, pairwise term | **all negative**, −0.0027 to −0.0147 |
| hyperparameter search: ridge, block weights, length scale | ridge +0.003, weights are noise on held-out |
| larger backbone (6B) | **in flight**, and it changes the backbone rather than the method |
| **representation choice** | **+0.040**, the only large positive in the campaign |
| structural block, side block | +0.0069, +0.0123 |

**The ledger is complete on one axis and empty on the other.** Everything that changes *how* the model uses what it sees is
negative; everything that changes *what* it sees is positive. That is a converged scientific position, and further optimisation
of the method is spending against a measured record.

**The 6B run does not change this.** If it helps, the method gains a better backbone and its structure is unchanged. If it does
not, the last information avenue closes too. **Either way the method is what it is.**

## The paper: yes, and it is a measurement paper

**For IJCAI 2027 AI4Science, 29 days to the abstract and 36 to the full paper.**

The paper's case is not a new model at a new best score. It is:

> **In this class of predictor the information is in what the kernel is allowed to see, not in how that information is adapted
> or compressed — measured across a complete grid of mechanisms, representations and supervision scales.**

**That claim is now unusually well supported**, because the negative side is exhaustive rather than illustrative: nine
mechanisms, three learned components up to ten million parameters, two information blocks, and a hyperparameter grid, all
measured on one panel with one protocol and one reporting convention.

**What needs to change in the draft, concretely:**

1. **The thesis sentence above belongs in the abstract.** The current draft leads with the method; it should lead with the
   finding.
2. **The complete ledger becomes a table**, not a paragraph. It is the evidence.
3. **The representation result is the headline positive** — +0.040, reproducible, and actionable for anyone using these models.
4. **The single-model result stays with its interval**, framed as the strongest single predictor this approach yields, at
   parity-with-a-lead rather than above the leader.
5. **The 6B result gets one paragraph whichever way it lands.**

**The honest risk**: two external reviews already put this at borderline / weak reject (6.0–6.5). **Nothing in the last two
weeks changes the score estimate.** What has changed is the completeness of the evidence, which is what a measurement paper is
judged on — and that is the strongest thing this draft can now say for itself.

## ProteinGym: yes in principle, with one real gap

**The good news is better than it was.** The submittable object is no longer the fused predictor — which is exactly the
"straight-forward ensemble" the policy rules out. It is a **single model**: one frozen representation, one side block, one
ridge, at **0.663 against the published leader's 0.657**.

Against the policy's stated bar:

| requirement | state |
|---|---|
| substantive method contribution | **yes** — per-residue rather than sequence-pooled representations, worth +0.040, which the policy names as "a new use of data/features" |
| not a straight-forward ensemble | **yes** — it is one predictor, and the ensemble route was abandoned |
| scores all mutants | 217/217 assays verified against the official mutant lists |
| open source, reproducible | code Apache-2.0; every reported number from a committed per-assay table by one command |
| **runs end-to-end on new inputs** | **no — this is the gap** |

**The gap is engineering, not science, and it is specific:** the submitted object must do `fit(training data) → score(new
instances)`. Everything currently reads cached features. To deliver that it needs the ESM-C forward pass, the side block
construction, and the ridge, inside a container that runs offline.

**That is roughly one week of work**, and it needs the feature-extraction recipe — which is now recovered (final layer, shift
−1, six views, delta weighted three times). **Before this week, that recipe was unknown and the deliverable was impossible.**

## The order to do things

| # | task | days | why first |
|---|---|---|---|
| 1 | the `fit → score` deliverable, with the recovered recipe | 5–7 | it is the only thing blocking both venues, and the paper's reproducibility claim depends on it |
| 2 | reframe the paper around the finding, add the ledger table | 2 | 29 days, and the draft is otherwise complete at 7 pages |
| 3 | run the 6B result into the paper | 1 | in flight; one paragraph either way |
| 4 | model card, licences, container, one-command reproduction | 2 | required by the policy and already drafted |
| 5 | submit | — | abstract 01-04, full 01-11 |

**Nothing on that list is research.** Every item is packaging, writing or engineering against a result that is already measured
and already reproduces.

## What must not happen

**Do not run another optimisation round before submitting.** The ledger says the expected value is zero, and this campaign has
already spent two weeks on three learned components that all came back negative. **The paper's contribution is now the ledger
itself, and it gets stronger by being complete, not by being extended.**

**Do not claim more than the interval supports.** +0.006 with an interval containing zero is a reproducible lead. It is
publishable as one, and overclaiming it is the single easiest way to lose the credibility the rest of the work has earned.

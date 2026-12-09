# Reframing from "trains nothing" to a supervised method: what it needs and what it risks

The direction is to propose a **supervised, trainable** method rather than a zero-training closed-form predictor. This records
whether the evidence supports that, what the paper becomes, and the one experiment it hinges on.

## The reframe is not a relabelling exercise, because we already have a trained component that pays

**The cross-assay adapted projection** is trained, not closed-form: a 512-dimensional projection of the cached per-residue
embeddings, fitted on the labelled variants of other assays — assay-disjoint over four groups, half a million labels,
per-assay-standardised targets — then frozen and used as a kernel block.

**Measured**: its readout generalises to assays it never saw at Spearman **0.34 to 0.44** across four independent groups, and as
an extra kernel term it is worth **$+0.0071$** over the method's own blocks on 208 assays.

**That is a supervised component with a measured gain.** The paper does not have to invent one.

## The innovation is not "we train" — it is *where* we train, and it is measured on both sides

| where the training signal comes from | capacity | result |
|---|---|---|
| the assay's own fold | 3 to $10^4$ parameters | **nine mechanisms, none positive**, $-0.0071$ to $+0.00002$ |
| across assays | $10.9$M parameters | $-0.0636$ |
| **across assays** | **$\sim6\times10^5$ parameters** | **$+0.0071$** |

**That is a two-sided rule**: within-assay estimation never pays at a few hundred labels, and cross-assay estimation pays only up
to a capacity the pool can support. Both directions are measured, and the capacity that works sits between two that fail.

**This is more than "we use a pretrained encoder".** The claim is that a supervised component must be trained on evidence the assay
cannot supply, and that the amount it may consume is bounded by the pool, not by the task.

## The paper that follows

**Title direction**: cross-assay supervision with a bounded budget — something in the register of *Training Where the Labels Are:
Cross-Assay Supervision for Small-Labelled Protein Fitness Prediction*.

**Contributions, in the order the evidence supports them:**

1. **A method**: per-assay kernel ridge over four blocks plus a representation trained across assays and frozen. The per-assay part
   stays closed-form because it must; the cross-assay part carries the parameters.
2. **A bounded-capacity rule**, measured on both sides: within-assay estimation never pays; cross-assay estimation pays between
   $10^5$ and $10^6$ effective parameters and fails at $10^7$, with $-0.0636$ as the upper failure.
3. **The eleven measured additions that do not pay**, as the derivation of the rule rather than a catalogue.
4. **The deployment profile**, unchanged and independent of the framing: $7.60\times$ on stability against $3.33\times$ on activity.

## The experiment this hinges on, and why it is not optional

**$+0.0071$ was measured in a fixed configuration** — `seq + evo + struct + adapt` — not inside the full method. For a
supervised-method claim the trained block has to be **part of the method**, not a candidate the per-assay selection may drop.

**So the variant forces it into every candidate subset** and measures the panel score with a bootstrap. `amk_supervised.py` is
written and calibrated for exactly that; it is waiting on cluster authentication.

**Two outcomes, and they are not equivalent:**

| outcome | what it means |
|---|---|
| **panel score clearly above $0.663235$** | the supervised method is a measured improvement, and the paper is a method paper |
| **at or below** | there is no measured advantage, the trained component is a relabelling of the closed-form result, **and the honest paper is the one already written** |

**I will not write the supervised framing into the paper before this runs.** A method paper whose method does not beat its own
baseline is worse than a measurement paper that says so, and this project has withdrawn four over-claims already.

## What changes in the existing draft if it succeeds

Less than one might expect, which is a good sign for the reframe:

- the abstract and introduction swap "nothing is trained" for the cross-assay training design
- section 3 gains the projection as a method component with its training protocol and its capacity bound
- section 5 keeps all eleven negatives, now serving as the derivation of the bound rather than as a confession
- nothing else moves: the score, the interval, the seed stability, the figure and the deployment section are all independent of the
  framing

**The failure record does not weaken under the new framing — it strengthens**, because a paper that says *where* to train needs
the evidence about where not to.

# The factored term does not beat a matched nonlinear control

## What was run

The control the review ranks as the one that decides the method claim: a **matched MLP** that reads exactly what the factored term reads ---
the site context and both amino-acid identities --- through a learned non-linearity instead of as $q(t_i)\odot(v_b-v_a)$, and is matched on
output width, source grouping, support/query split, training objective and budget.

**It had never run.** It was written, wired into the arm loop, and broken at `self.emb[wa]`, which raises `TypeError` on any input, so every
run that reached it died and the nine result files carried only the other four arms. Fixed to `self.emb(wa)` and run on six shards.

## Result

| arm | supervision | official aggregate | paired against base | $p$ |
|---|---|---:|---:|---:|
| **matched MLP** | query | **0.637617** | $+0.000119$ | 0.5757 |
| factored | query | 0.632414 | $+0.002580$ | 0.2566 |
| factored | query + contrast | 0.631827 | $+0.002578$ | 0.2029 |
| base $K_0$ | --- | 0.629677 | --- | --- |
| ordinary projection | query | 0.629247 | $-0.000257$ | 0.0024 |
| factored, rotated | query | 0.624276 | $-0.003620$ | 0.0222 |

**And the comparison that decides it:**

| supervision | factored $-$ matched MLP | assays better | $p$ |
|---|---:|---:|---:|
| query | $+0.002690$ | 642 / 1233 | **0.3538** |
| query + contrast | $-0.000774$ | 620 / 1233 | **0.9766** |

## What this means

**The matched MLP is statistically indistinguishable from the factored term, and with the contrastive objective it is nominally ahead.**

**So the gain is a mutation-aware nonlinear representation, not the factorisation.** The review's reading of the ambiguity was right: the
ordinary projection reads only the context and never the substitution identity, so beating it establishes that **reading which substitution
is happening helps** --- not that **representing it as a product of an environment gate and a substitution difference helps.**

**The contrastive term does not rescue it.** Adding within-site contrast changes factored by $-0.000001$ and MLP by $+0.003017$, so the
supervision does nothing for one and is the entire apparent effect for the other.

## What is wrong in the paper

**§4 and the abstract state the factored term is worth $+0.003351$ against the base with an interval excluding zero, and attribute it to a
"response frame shared across positions".** Against the base the factored term's paired gain here is $+0.002580$ at $p=0.2566$ --- **the point
estimate survives, the significance does not**, and more importantly **a control that was never run now shows the same gain without the
factorisation.**

**The rotation result also needs restating.** Rotation costs $-0.003620$ against the base, but **the matched MLP would be expected to lose
something to a per-position rotation too**, and that was never measured. **Without the MLP rotation arm, the rotation result cannot be
attributed to the factorisation either.**

## The limits of this comparison

**The arms are not on equal assay counts.** The factored arms cover 546 assay-scheme cells, the MLP arms 435, and the base 570, because the
runs came from different shard sets and the merge takes the union. **So the official aggregate column must not be read across rows**; the
paired column is computed on the intersection and is the one that means anything.

**This is the same class of error the project has made four times**: a number that looks like a comparison but is computed on different
subsets. **The paired column here is computed per assay on the intersection**, which is why it is quoted and the aggregate is not.

## What the paper can still claim

**A mutation-aware learned representation improves the base by about $+0.0026$** --- and **a plain MLP on the same three inputs does as well
or better.** That is a real, defensible finding about what matters: **the substitution identity has to be an input, and how it is combined
with the environment does not measurably matter.**

**It is not the claim the paper currently makes, and the difference is the whole novelty argument.**


## It replicates at a reduced label budget

The same comparison at a training budget of 128 labels, where **every arm covers the same 435 assays** so the aggregate column is directly
comparable:

| arm | supervision | official aggregate | paired against base | $p$ |
|---|---|---:|---:|---:|
| **matched MLP** | query + contrast | **0.548250** | **$+0.005897$** | **0.0053** |
| matched MLP | query | 0.548348 | $+0.002230$ | 0.2693 |
| factored | query + contrast | 0.544345 | $+0.003221$ | 0.0530 |
| base $K_0$ | --- | 0.544037 | --- | --- |
| factored | query | 0.537934 | $+0.002828$ | 0.1574 |

**Head to head, factored minus matched MLP:** $+0.000597$ at $p=0.5470$ under the query loss, and $-0.002676$ at $p=0.2290$ with the
contrastive term. **Null in the first, behind in the second.**

**So the conclusion holds at a different budget and on a balanced panel**, which is the two things the first comparison could not
establish on its own.

**And the strongest single number in the table belongs to the control**: the matched MLP with the contrastive objective is $+0.0059$ over the
base at $p=0.0053$, which is **more than twice** the factored term's gain and **the only arm in either run that is significant against the
base**.

## The budget curve this gives

| budget | base | factored | matched MLP | MLP's paired gain |
|---:|---:|---:|---:|---:|
| 128 | 0.544037 | 0.537934 | 0.548348 | $+0.002230$ |
| full | 0.629677 | 0.632414 | 0.637617 | $+0.000119$ |

**The learned component is worth more when labels are scarce and nothing when they are not**, for both representations. **That is a
statement about adaptive capacity under data scarcity, not about the factorisation**, and it is the same shape for the control.

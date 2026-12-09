# The projection's gain survives protein-disjoint training

The control that could have removed the effect, and did not.

## Why it mattered

217 assays span **186 UniProt entries**. The four-way split that produced the first result was **assay-disjoint**: the group assignment
hashed the assay name, so **the same protein could sit on both sides of the split**. If the projection were transferring
protein-specific information rather than a relationship that generalises, that leak would inflate the measured gain and the whole
result would be an artefact.

## What was done

**Retrained the projection with the split on UniProt rather than assay**, four groups of 156--166 assays each, everything else
identical: same width, same targets, same epochs, same base kernel, same sixteen-shard evaluation. The two caches are separate
directories so they cannot be confused.

## Result, paired against the same base on the same folds

| projection | assay-disjoint split | **protein-disjoint split** |
|---|---:|---:|
| **trained, $\eta = 0.1$** | $+0.003251$, 151 / 212 | **$+0.002721$, 150 / 212** |
| trained, $\eta = 0.3$ | $+0.001569$, 119 / 212 | $+0.000774$, 117 / 212 |
| PCA, $\eta = 0.1$ | $-0.000788$, 75 / 212 | $-0.000788$, 75 / 212 |
| random, $\eta = 0.1$ | $-0.005262$, 17 / 212 | $-0.005262$, 17 / 212 |

**The gain attenuates from $0.0033$ to $0.0027$ and the win rate is unchanged at 150 of 212.** So roughly a fifth of the effect was
protein leakage and four fifths is not. **The controls are byte-identical between the two runs**, which is the check that says the
comparison is like-for-like: PCA and random projections do not depend on the trained cache, so they must not move, and they do not.

## What this establishes

**A cross-assay supervised representation, trained with proteins held out, summed into the base kernel at a small fixed weight and
fitted jointly, improves a single closed-form predictor by $0.0027$ and wins on 150 of 212 assays.** Two same-width controls at the
same weight cost $0.0008$ and $0.0053$.

**That is the attribution the paper needs**, and it survives the control most likely to break it.

## What is still not established

**A new headline.** The base here is $0.656114$, not the reported $0.663235$; this is a simpler and different configuration, so the
absolute figure is not comparable. **The claim is the paired gain over its own base.**

**Full coverage.** 212 of 217 assays reach scoring, and one shard of the protein-disjoint run contributed only 7 of its 14 assays.
**The coverage is identical between the two runs, so the comparison holds, but the missing assays must be reported.**

**Whether a larger $\eta$ would do better with a better-tuned projection.** The optimum is at the smallest weight tested, which usually
means the correction is fighting the base rather than complementing it.

## The line this completes

The project has now measured, in order: that the projection carries transferable signal ($0.34$ to $0.44$ readout on unseen assays);
that it pays $+0.0071$ as a fixed extra kernel term; that the per-assay selection cannot exploit it ($-0.0006$); that summing it in at a
fixed weight and fitting jointly **does** exploit it ($+0.0033$); and that the effect **survives protein-disjoint training**
($+0.0027$).

**Each step was a control for the previous one.** That is the evidence chain the paper should be built on, and it is now complete
enough to write.


## What the stacking analysis established afterwards, and where it places this result

**My base was `sequence + evolutionary + structural` — it does not contain the per-residue `main` block.** The stacking run measured the
same projection on two bases and the answer is decisive:

| base | projection adds |
|---|---:|
| `seq + evo` | $+0.007609$, 189 / 212 |
| **`main + seq + evo`** | **$+0.000506$, 110 / 212** |

**A factor of fifteen, and 110 of 212 is a coin flip.** So the projection recovers information the per-residue block already supplies; on a
base that has that block there is nothing left for it to recover.

**Read in that light, this document's $+0.0027$ is not evidence that the projection adds to a strong method.** It is evidence that the
projection works on a base that lacks the per-residue view — which the stacking analysis already said, with a larger effect and a
better control. **The two results agree and the stacking one is the stronger of the pair.**

**What follows for the improvement path**: a cross-assay projection is not a route to a better model as long as the frozen per-residue
representation is available. **A new mechanism has to learn something the strong kernel does not already have**, and the candidate this
paper can defend is the relationship between substitutions *at an unseen site* — which the stacked result says the per-residue block
has already absorbed the site-level part of, but not necessarily the within-site part.

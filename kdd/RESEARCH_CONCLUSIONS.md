# The research questions, answered

Everything below was measured on the 212-assay common panel, strong base `main + seq + evo`, official aggregation, paired against the
same base on the same folds. Predictions from these runs are saved for the analyses that still need them.

## 1. Does supervision add anything to a strong frozen representation?

**Yes, and it is small.**

| configuration | paired difference | assays won | Wilcoxon $p$ |
|---|---:|---:|---:|
| **trained projection, $\eta = 0.01$, 12 epochs** | **$+0.001479$** | **130 / 201** | **$<0.0001$** |
| trained projection, $\eta = 0.01$, 3 epochs | $+0.000839$ | 126 / 202 | $<0.0001$ |
| **rank-one direction of the same projection** | **$+0.001291$** | **132 / 201** | **$<0.0001$** |
| within-site centred projection | $-0.001150$ | 61 / 201 | $<0.0001$ |
| PCA of the same width | $+0.000076$ | 118 / 201 | 0.0096 |
| random of the same width | $-0.000382$ | 49 / 201 | $<0.0001$ |

**The ordering across the three projections is the attribution**: trained and its rank-one direction both clear the PCA and random
controls by an order of magnitude, and both controls sit at or below zero. **The supervision is doing the work.**

## 2. Was the projection under-trained? Yes.

**Twelve epochs took the rank loss from $0.554$ to $0.530$ and the contribution from $+0.000839$ to $+0.001479$** --- an increase of
$76\\%$. The three-epoch run was not converged and the number it produced was an underestimate. **This was the one open question I flagged
after the first round and it resolved in the direction that favours the method.**

## 3. Is the gain a scalar prior or a multi-dimensional geometry?

**Mostly scalar, not entirely.**

**The first principal component of the projection, used as a one-dimensional kernel, recovers $+0.001291$ of the $+0.001479$ --- about
$87\\%$.** So the cross-assay supervision is largely learning a single fitness direction, and a learned scalar prior would capture most of
what this component does.

**The remaining $13\\%$ is real and is what a multi-dimensional geometry buys.** At three epochs the rank-one direction was *better* than
the full projection ($+0.00116$ against the full one's weaker trained value), so **the geometry only pays once it is trained enough** ---
which is consistent with the training finding above and is the reason the two questions had to be answered together.

**Positioning consequence**: a one-dimensional learned prior built from a neural network is close to what CLOCK's `CLOCK-GP+CNN-ZS` already
does. **The multi-dimensional remainder is the part that would have to carry a novelty claim, and it is $13\\%$.**

## 4. Does the within-site mechanism work?

**No, in the form it was proposed.**

**Centring each site's projection vectors on that site's training mean gives $-0.001150$ with 61 of 201 assays won** --- worse than the
untrained control and worse than doing nothing. It strips the site-level component as designed and takes the useful part with it.

**That is evidence about centring, not about the hypothesis.** A differently constructed within-site mechanism is still untested, and the
saved predictions exist to check whether the method has within-site capability at all before building one.

## 5. Does protein-disjoint training change the answer?

**It attenuates without removing it.** On the weaker base the projection gives $+0.0033$ with assay-disjoint grouping and $+0.0027$ with
UniProt grouping, 151 and 150 of 212 assays won. **About a fifth of the weak-base effect was protein leakage; four fifths was not.**

## What this means for the paper

**The method contribution that survives is**: a cross-assay supervised component, small in size but statistically unambiguous and
separable from two same-width controls, whose contribution grows with training and whose geometry is mostly one-dimensional. **The
honest claim is a learned scalar fitness prior with a small multi-dimensional residual, worth about $0.0015$ on a strong base.**

**What does not survive**: the within-site response mechanism as implemented, and the idea that the projection adds much to a base that
already has the per-residue block --- it is worth fifteen times more on a base without it.

## What is still owed

**The site-level decomposition.** Predictions from these runs are saved (3,015 rows, 201 assays, with site positions) and the analysis is
written; it is queued. **It answers whether the method orders positions better than substitutions within a position**, which is the
precondition for any within-site mechanism and the last open item from the reviews.

**A normalised $\\eta$.** The paper defines it as an average and these runs used an unnormalised sum, so the two scales differ and the
large-$\\eta$ degradation here is partly a ridge artefact.

**One full run at panel level rather than shard level** for the 12-epoch projection, so the panel aggregate can be quoted beside the
paired differences.

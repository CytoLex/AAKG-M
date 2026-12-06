# The single model's deployment profile, measured

Every deployment number in the previous draft belonged to the fusion and could not be carried over. These are the single
model's own, computed where its predictions exist: per (assay, scheme, fold), what fraction of the true top of the list falls
inside the predicted top of the same size.

## Recall and lift, 217 assays

| top of the list | recall | lift over a random ranking |
|---|---:|---:|
| **top 1%** | **0.1204** | **12.04x** |
| **top 5%** | **0.2548** | **5.10x** |
| **top 10%** | **0.3555** | **3.56x** |

## Against the four-expert fusion this paper used to report

| | fusion (0.692) | **single model (0.663)** |
|---|---:|---:|
| top 1% recall | 0.115 | **0.1204** |
| top 5% recall | 0.241 | **0.2548** |
| top 10% recall | 0.346 | **0.3555** |
| lifts | 11.5x / 4.82x / 3.46x | **12.04x / 5.10x / 3.56x** |

**The single model is at or slightly above the fusion at the top of the list, despite a lower aggregate Spearman.** That is a
real result and not an accident of the restructure: the fusion's advantage is spread across the ranking, while what a
prospective experimenter reads is the shortlist.

**It also strengthens the paper's thesis rather than weakening it.** If a closed-form model that trains nothing matches the
fusion on the shortlist, then the four-expert fusion was buying very little where it matters — which is the same conclusion
the fusion paper reached by a different route.

## The category pattern is preserved

| category | top 5% recall | lift | n |
|---|---:|---:|---:|
| **Stability** | **0.3749** | **7.50x** | 66 |
| Binding | 0.2625 | 5.25x | 13 |
| Expression | 0.2121 | 4.24x | 18 |
| OrganismalFitness | 0.2092 | 4.18x | 77 |
| **Activity** | **0.1678** | **3.36x** | 43 |

**The 7.50x-against-3.36x gap between stability and activity is the single model's own**, and it is the same phenomenon the
previous draft reported at 7.7x against 3.4x. **The claim transfers; the numbers are now the single model's.**

That matters because the claim is the paper's motivating one: **an aggregate rank correlation is not a deployment
specification**, because the shortlist a model returns is usable on stability assays and nearly useless on activity ones.

## By split scheme

| scheme | top 5% recall | lift |
|---|---:|---:|
| random | 0.3549 | 7.10x |
| modulo | 0.2235 | 4.47x |
| **contiguous** | **0.1861** | **3.72x** |

Same ordering as the aggregate score, and the same weak point: the contiguous split, where the method is behind Kermut.

## What this closes and what it does not

**Closes** the last empirical gap in the restructure. The paper now has a deployment section whose every number belongs to the
model it describes.

**Does not** establish that the single model is better than the fusion — it is better at the top of the list and worse in
aggregate, and both belong in the paper. **The honest sentence is that the two are comparable on the shortlist and the single
model is the one that trains nothing.**

## One caveat that must travel

The recall at top 1% rests on small counts by construction — one percent of an assay's variants can be a handful — so the 12x
lift is the least stable of the three figures. The top 5% figure is the one to quote.

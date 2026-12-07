# The law's headline number was an implementation artefact, and here is what is left

**A bug invalidates the most striking result of the last several hours.** This is the correction, written before anyone reads
the claim.

## The bug

The estimator splits the 10,368-dimension main block into K groups by striding: `block[:, g::K, :]` over the **nine** chunks the
block actually contains.

- **K ≤ 9**: every group receives one or two chunks. Valid.
- **K = 16**: groups 0–8 receive one chunk each and **groups 9–15 receive nothing** — an empty slice.

An empty group is not skipped. Its distance matrix is all zeros and `exp(-0/1)` is **all ones**, so **every empty group
contributes a constant kernel multiplied by its weight.** With seven of them and weights up to 1, the kernel is dominated by a
constant term.

**So "estimating sixteen weights" was never measured.** What was measured at K = 16 is "add seven constant kernels", which is a
different and obviously bad model.

## What that invalidates

| result | status |
|---|---|
| dose-response at K = 1, 2, 4, 8 | **valid** |
| **dose-response at K = 16 (−0.030)** | **invalid** |
| **the label curve (all of it — it used K = 16)** | **invalid** |
| **the selection-bias experiment (K = 16)** | **invalid** |
| the cross-assay median split (3.4×) | **invalid** |

**Every "headline" from the last four experiments rests on K = 16.** The −0.030, the 3.4×, the plateau below 800 labels, the
persisting cost at 3,200 labels, the finding that search does not hurt — **all of it came from a configuration that was quietly
adding seven constant kernels.**

## What survives, and it is smaller

The valid doses are K = 1, 2, 4, 8, pooled over 116 assays:

| weights estimated | change from none |
|---:|---:|
| 1 | — |
| 2 | −0.001270 |
| 4 | −0.002528 |
| 8 | −0.008725 |

**Monotone, in every shard, and ending at −0.009 rather than −0.030.** A real dose-response — **one third the size of the
retracted one.**

## What this does to the paper

**The section that was going to be the answer to the desk-reject clause cannot be written from these results.** The engine of
that claim was a number that came from a bad configuration.

**What a corrected version would need**, and it is one experiment: **a splitting scheme where K can be varied without
degenerating**, which means splitting the block by *dimension* rather than by *chunk* — 10,368 contiguous dimensions divided
into K equal pieces works for any K, and the chunk structure stays untouched.

**The paper should still be submitted on what is solid.** The per-residue finding (+0.040), the eleven negative mechanisms, the
oracle bound, the single model at 0.663 — **none of those depend on this section**, all of them were measured independently, and
all of them reproduce from a committed table.

## The process point, which is the real one here

**This bug survived because the experiment produced a beautiful result.** A monotone dose-response, a 3.4× split, a plateau —
every one of them is what the hypothesis predicted, and a shape that matches a theory is exactly when a bug is hardest to see.

**What would have caught it**: nothing in the analysis, because the analysis was correct on the numbers it was given. **What
would have caught it is a check that a group is non-empty — one `assert` in the splitter.** The same class of failure as the
217 empty feature files two weeks ago: **an artefact that reports success.**

**And the reason it was caught at all**: the selection-bias experiment came back with the *opposite* sign to its hypothesis,
which forced a look at the code that produced the dose-response. **A result that agrees with the theory would not have been
opened.**

**That is worth more to the paper than the section was.** The protocol's value is not that it produces results; it is that a
prediction failing sends someone into the code.

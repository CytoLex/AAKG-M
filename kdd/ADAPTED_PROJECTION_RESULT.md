# Cross-assay adapted projection: the intermediate signal is positive, the final test is unfinished

## What was run

A projection from the cached per-site embeddings to a 512-dimensional hidden space, trained on **assay-disjoint groups** to
predict each assay's standardised label. Four groups; a group's embeddings come from a projection trained only on the other
groups' 500,000-odd variants. This is the regime the per-fold attempts never reached, and it costs a fraction of LoRA on the
backbone because the embeddings are already on disk — no backward pass through ESM-C and no re-extraction.

## The intermediate signal, and it is positive

**On an assay the projection never saw, its scalar readout correlates with the true label at Spearman 0.34 to 0.44**, across
four independent groups:

| held-out group | readout Spearman | assays |
|---|---:|---:|
| 0 | 0.3942 | 40 |
| 1 | 0.3632 | 39 |
| 2 | 0.4106 | 40 |
| 3 | 0.3719 | 40 |

**This is the first positive result in the supervision direction in this work.** Every previous cross-assay attempt was
negative — the linear prior gave −0.0013 to −0.0060 — and here a nonlinear projection from the same cached features
generalises across assays to the level of 0.4.

It does not settle whether the kernel benefits, but it does establish that **transferable signal exists at that level**,
which the linear negative had left open.

## The final test is unfinished

The step that matters — using the adapted projection as a candidate block inside the per-assay kernel — **ran but produced
no rows**: over 215 assays the closed-form solve returned nothing, and the diagnostic that was supposed to surface the
exception printed nothing either. So the failure is not in the training, and it is not yet located in the kernel test.

**I have not answered the question I set out to answer.** What exists is a positive intermediate and an unfinished final.

## What the intermediate does and does not license

**Does**: the hypothesis "a geometry adapted across assays carries information a frozen one does not" is now better supported
than it was. The prior evidence was a linear readout on a random projection, which is a weak test; this is a nonlinear encoder
trained on the same data and it generalises at 0.4.

**Does not**: license spending GPU days on backbone adaptation. A 0.4 readout against a kernel that already scores 0.66
could easily be a weaker description of the same information, and every one of the five additions tried at the kernel level
after the structural block returned neutral.

## Where to pick this up

The bug is narrow and the fix is mechanical: the kernel test's `solve` returns `None` for every assay on input that the
training path handled fine, and neither the exception nor the block statistics reached the log. Two lines — print the
exception and the per-block finite check — were added for exactly that and produced no output, which means the failure occurs
before the first solve is attempted rather than inside it.

**Until that runs, the honest statement is: cross-assay adaptation shows transferable readout signal (0.34–0.44), and
whether that signal helps the kernel is untested.**

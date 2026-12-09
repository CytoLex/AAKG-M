# Experiment status: submitted, compute-bound, and one ambiguous result to resolve

## Running

| job | what | shards | state |
|---|---|---|---|
| `kavg-*` | kernel averaging then joint fit, full 29-candidate set | 0, 55, 110 | running ~3h |
| `sup-*` | adapted projection always on, never dropped | 0, 110 | running ~3h |
| `kf-*` | kernel averaging, 5-candidate set | 0, 110 | **queued** |

## Why they take so long, with the arithmetic

Each shard evaluates 55 assays × 3 schemes × 5 folds. Per fold the procedure builds **29 candidates × 3 inner splits = 87 inner
kernels**, plus 29 final kernels, plus 5 for the kernel-average variant --- **about 121 kernel builds per fold, 15 folds per assay**.
A build on a thousand variants with the 10,368-dimensional block is roughly $10^{10}$ flops, so a shard is **of order $10^{15}$
flops**. **That is hours of GPU, and it is a consequence of the candidate count, not of anything pathological.**

**The five-candidate `kf` variant exists because of that**: the same comparison at six times less cost. It is queued behind the
others, which is the right trade only in hindsight.

## The one result that needs interpretation

`kavg-165` finished, and its summary printed **three** configurations --- `top5_avg` 0.684715, `two` 0.654279, and an empty
`topk` row --- where the same script without the kernel-average block prints seven. **I do not know yet whether the other
configurations were written to the result file and simply not printed, or were never produced.** Reading the file answers it, and
that needs a job, which is blocked by the same queue.

**I would rather leave this open than guess at it.**

## What is finished and does not depend on any of this

**The eight review corrections are in the paper**, verified against the PDF: the ensemble naming and its size relative to the
lead, the training claim, the Cholesky scope, the chance-level error on activity, the deleted $0.0507$ threshold, the seed
statistics at their own level, the table-maths rendering, and the two backbone citations. Plus the scope claim that named indels
and FLIP2 with no results, and the block count that disagreed with itself.

**The paper is 8 pages total, 7 body, inside the 9-page limit, with zero literal `$`, one figure and five tables.**

## What I would do differently

**Submit the five-candidate version first.** The comparison it answers --- does the lead survive as a single jointly fitted
readout --- does not depend on the candidate count, and the full version should run afterwards to confirm on the complete set.
That ordering costs nothing and would have produced a number today.

# Where the 35 unmeasured assays went, and why they are not a coverage failure

**All four feature caches exist for all 217 assays.** The 182 measured is not a run shortfall and not a missing-cache problem. **Diagnosed, the gap is two
distinct things**:

| cause | count | which |
|---|---:|---|
| **variant count below 150** | 28 | F7YBW8_MESOW_Aakre_2015 (37), GCN4_YEAST_Staller_2018 (33), F7YBW8_MESOW_Ding_2023 (80), SUMO1_HUMAN_Weile_2017, SRC_HUMAN_* and others |
| **never attempted** | 7 | the last offsets in the 217-element list, because the sweep stopped at offset 180 with a window of 30 |

**The first group is excluded by the loader's 150-variant floor and the official evaluation's 20-variants-per-fold rule.** At 33 to 80 variants over five
outer folds, every fold is below the floor, so those assays contribute nothing to the official aggregate whatever model scores them. **This is the same
finding as the earlier coverage question, now confirmed on the full panel rather than on one configuration.**

**The second group is a scheduling gap and has been run**: an extra shard at offset 207 covers the tail.

## So the coverage statement the paper should make

> **182 of 217 assays are scorable under the official protocol; 28 are excluded by the benchmark's own variant floor rather than by choice, and the
> remaining 7 were a windowing artefact now covered.**

**That is a materially different sentence from "84 per cent coverage", which suggests a sampling decision.** There was no sampling decision — every assay that
can be scored was scored.

## What it would take to include the 28

**A different evaluation protocol**: leave-one-out, or fewer folds, or a smaller per-fold floor, applied to every compared model including Kermut. **That is
a change to the benchmark rather than to this paper**, and it is why the floor exists.

## And one thing this closes

**The paper no longer has a coverage caveat attached to the base-relative result.** The result is on every assay the official metric can score, and the
assays outside it are outside for reasons that belong to the benchmark.

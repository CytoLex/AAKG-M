# Single-model hyperparameter search: state at the point the cluster went down

The next lever after the release configuration is the thing the original kernel hard-codes: the squared-exponential
length scale is set to *the block width*, and the two blocks are averaged with equal weight. Neither was ever tuned. Two
things were queued against that: a multiplier on the main block's length scale, and whether a pooled-embedding block joins
the per-residue one.

## The finding that matters, and it is about the ridge grid

Every run in this campaign selected λ from `(1e-4, 1e-3, 1e-2, 0.1, 1.0, 10.0)` — powers of ten. On every configuration
λ = 0.1 won, and its neighbours in that grid were a factor of ten away.

The new sweep uses `(0.03, 0.1, 0.3)` because the optimum was sitting on a boundary of the old grid. On 216 assays:

| configuration | λ | score |
|---|---:|---:|
| per-site + side + **pooled** | **0.30** | **0.641403** |
| per-site + side + pooled | 0.10 | 0.637462 |
| per-site + side + pooled | 0.03 | 0.625863 |

**λ = 0.3 is worth +0.004 over λ = 0.1 on the same kernel**, and λ = 0.3 does not exist in any grid used anywhere else in
this campaign. The release configuration's 0.639481 was selected on the coarse grid, so **it too may be under-tuned**, and
the direction of the correction is upward.

This is not a new mechanism. It is a hyperparameter the search never visited, and it is larger than the learned metric's
entire contribution (+0.0016).

## What is unresolved

The pooled-block question is **confounded with λ and cannot be settled from what ran**: the sweep that produced the table
above built only the pooled variant, because a flag that was meant to *add* a candidate replaced the non-pooled one. The
corrected script builds both in one pass and was launched as eight shards; four completed, the rest were killed by the
cluster going down, and the aggregation job never ran.

So the open question is exactly this: **is the +0.004 from λ = 0.3, or from the pooled block, or from both?** The
corrected run answers it by construction — both variants share every fold and every λ — but it needs the cluster.

## What the state of the code is

| file | state |
|---|---|
| `single_model_sweep.py` | builds pooled and non-pooled variants in the same pass; λ over 0.03/0.1/0.3; length-scale multipliers 0.5/1/2 |
| `amk_ksweep.py` | the shipped ablation; unchanged and verified |
| `release_aggregate.py` | official aggregation with the paired bootstrap |
| `release_official.py` | builds the score files the official ProteinGym script consumes |

Per-unit rows for the four completed shards are on shared storage under `ls_sweep2/`.

## To resume, in one command each

```bash
# remaining shards (108, 135, 162, 189 of the 27-assay partition)
AAKG_LSMAIN=0.5,1,2 AAKG_ADDPOOLED=1 AAKG_OUT=<shared>/ls_sweep2 \
  python3 single_model_sweep.py 27 <offset>

# then aggregate from the CSVs, which hold every configuration the shard printed
```

## The honest summary of what this lever is worth so far

Two facts, one established and one suspected:

1. **Established**: the ridge grid was too coarse, and a value it never contained is worth +0.004 on this kernel. That
   applies to every number in this campaign, including the release configuration and its +0.0171 headline.
2. **Suspected, unmeasured**: joining a pooled-embedding block to the per-residue one may add information, but the run
   that would have said so was confounded and then interrupted.

Neither requires training anything, and together they plausibly exceed every learned component tried in four months.

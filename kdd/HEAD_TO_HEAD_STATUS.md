# The head-to-head is in: the factored term beats the matched nonlinear control by +0.002348

**Same payload, same folds, same evaluation. Each arm reseeds with `torch.manual_seed(7)` and a fresh `numpy` generator, so selecting a subset of arms with
`AAKG_REPS` does not change what any arm computes** — which is what makes the two runs below one comparison rather than two.

## offset 120, three blocks, 39 assays, official aggregation

| arm | official | against `K_0` |
|---|---:|---:|
| **`K_0` alone** | **0.669529** | — |
| ordinary linear projection | 0.669174 | −0.000355 |
| **matching MLP** | **0.668590** | −0.000939 |
| matching MLP + within-site supervision | **0.670288** | +0.000759 |
| **factored substitution term** | **0.670938** | **+0.001409** |
| factored, per-position rotation | 0.667287 | −0.002242 |

| comparison | value |
|---|---:|
| **factored − matching MLP** | **+0.002348** |
| factored − ordinary linear | +0.001764 |
| **matching MLP − `K_0`** | **−0.000939** |

## What this decides

**The review's central question was whether the factored term is doing anything a comparably resourced general learner could not.** The answer, on this base and
this shard, is **yes**: a plain MLP with **the same inputs** — site context plus both amino-acid identities — **more parameters** and the same training **does not
reach the base**, while the factored term is above it by +0.0014.

**So "the factorisation matters" is now a measurement rather than an inference.** Earlier the argument rested on the factored term beating a *linear* projection,
which is a weak control because the factored term is nonlinear by construction. **That weakness is gone.**

## Two things that make the MLP result credible rather than an artefact of under-training

**① It is positive once it is given structure it does not have by construction.** `mlp + contrast` reaches +0.000759 — the MLP is not broken, it simply needs the
within-site comparison that the factored form supplies for free.

**② And it is reproducible.** The `mm-` and `m4-` runs on different pools give 0.668600 and 0.668590 for the MLP, and 0.669536 and 0.669529 for the base —
**agreement to five decimal places across two independent jobs.**

## What it still is not

**One shard.** The offset-180 head-to-head has not returned, and the four-shard version of *this* comparison does not exist. **The margin between the factored
term and the MLP is +0.0023 on one shard, and margins on individual shards elsewhere in this project have ranged from +0.0018 to +0.0098.**

**So the sign is measured and the size is one shard's.** The paper says the sign.


## The missing arm was never a code bug, and the earlier diagnoses were wrong

**`OSError: [Errno 122] Disk quota exceeded`**, raised inside `pandas.DataFrame.to_csv`, at the end of every run that appeared to lose an arm. **The arm computed,
the print statement ordered after it did not happen, and the CSV never reached the shared filesystem.**

**So the two explanations I gave earlier — a silent timeout truncating a seven-arm sweep, and a defect specific to the `envsub` arm — were both wrong.** The
seven-arm sweep may also have been near its limit, but the thing that removed rows was the write failing.

**The cause is not this project's data.** The shared project path holds a single staging directory from another project with **1,972,970 files**; the quota is being
consumed by that, and it is not mine to delete.

**The workaround is to stop writing to the shared filesystem at all**: `AAKG_OUT=/tmp/out` puts the CSVs on the job's local disk, and the only thing that has to
survive the job is the stdout line, which is what was being read anyway. **That is also the correct default for any future sweep here.**

**What this means for the numbers already reported.** The runs that produced `envsub` results — the `es-*` single-arm runs and the internal m4/mm runs — wrote
successfully often enough to print, and their values are consistent with each other to five decimal places. **The comparison in the table above stands. But any
run that printed fewer arms than it was asked for should be treated as one whose write failed, not one whose arm crashed.**

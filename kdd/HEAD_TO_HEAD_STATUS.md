# The head-to-head: what is measured, what is queued, and why the cross-run numbers are not used

## The question

**Does the factored substitution term beat a comparably resourced general learner?** The control is `MatchingMLP`: the site context and **both** amino-acid
identities as embeddings, matched on output width and training, differing only in that the inputs enter through a learned non-linearity rather than as
`q(t) ⊙ (v_b − v_a)`.

## What is measured, from one internally consistent run

`mm-120`, four arms in the same process, same folds, same eval assays:

| arm | official | against `K_0` |
|---|---:|---:|
| `K_0` alone | 0.669536 | — |
| ordinary linear projection | 0.669176 | −0.000360 |
| **matching MLP** | **0.668600** | **−0.000936** |
| matching MLP + within-site supervision | **0.670304** | **+0.000768** |
| factored term, per-position rotation | 0.667281 | −0.002255 |

**The plain MLP does not reach the base.** That is a real result about the MLP and it is the first evidence that the factorisation is not simply "a nonlinear use
of the substitution identity".

## What is NOT used, and why

**The factored arm is missing from that run**, so there is no head-to-head in it. **The obvious workaround — comparing the factored arm from one run against `K_0`
from another — was computed and then discarded**, because those runs used different payloads and their `K_0` values differ by up to **0.009** at the same offset.
**Pairing one run's treatment with another run's control would produce a number, and a misleading one.**

**The correct comparison is queued**: a three-arm run (`none`, `mlp`, `envsub`) at two offsets, which fits inside the time limit that the seven-arm sweep did not.
**It has not returned.**

## What the seven-arm sweep got wrong, and it is worth recording

**The arm list grew to seven** (`none`, `ordinary`, `mlp`, `envsub`, `envsub_rot`, `mlp_rot`, `ordinary_rot`) — a full 2×2 of representation against rotation plus
the baselines. **Seven arms × two supervision settings × three schemes × five folds does not complete inside the job's time limit**, which is why earlier runs
printed four or five arms and reported `exit 0`: the timeout was silently truncating the work.

**The fix is to split the arm set across jobs**, which is what the queued run does and what any future sweep should do.

## What the paper says now, and what it does not

**Nothing in the paper claims the factored term beats a matching MLP.** It claims the factored term beats the base and that an ordinary — linear — projection does
not. **Both are measured. The MLP comparison is the one that would turn "the factorisation matters" from an inference into a result, and it is pending.**

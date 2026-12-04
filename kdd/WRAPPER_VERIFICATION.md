# Does the fit-then-score wrapper reproduce the released numbers?

Run on three assays spanning the size range, against the released per-assay values in the committed artefact. Scoring is
per held-out fold then averaged, which is the official protocol.

| assay | variants | wrapper | released | difference |
|---|---:|---:|---:|---:|
| SR43C_ARATH_Tsuboyama_2023_2N88 | 889 | 0.936213 | 0.944352 | −0.0081 |
| FKBP3_HUMAN_Tsuboyama_2023_2KFV | 1237 | 0.860812 | 0.866373 | −0.0056 |
| KKA2_KLEPN_Melnikov_2014 | 4960 | 0.810380 | 0.827503 | **−0.0171** |

**The wrapper works.** Every score lands in the published range for its assay, none is implausible, and no fold fails to
solve.

## It is not an exact reproduction, and the residual is only partly explained

`compute_fitness.py` averages over **one** inner-split seed; the released artefact averages over **three**. That accounts
for part of the deficit but probably not all of it: the per-assay standard deviation across seeds measured earlier is
0.0029, so single-versus-triple averaging should cost about 0.002, and KKA2's gap is 0.017 — six times that.

**So there is at least one difference between the wrapper and the experiment code that I have not identified.** Candidates,
in the order I would check them: the candidate subset list may not match exactly; the wrapper does not reproduce the
experiment's per-fold ridge grid (it uses 0.3 fixed while the sweep selected per fold from 0.03/0.1/0.3/1.0); and the
experiment's `top5_avg` averages ranks over the five candidates that a **three-rep** inner score ranked, while the wrapper
uses three reps but a single prediction pass.

**None of these is known to be wrong, and none is known to be right.** The wrapper is a faithful transcription of the
described method; it is not a verified reimplementation of the measured one.

## A scoring error the verification itself caught

The first run computed one Spearman over all five folds' predictions pooled, rather than per fold and averaged. That
under-reported every assay by 0.001 to 0.014 and made the gap look twice as large as it is. **The official metric averages
the scheme per assay, and within a scheme the folds are averaged too.** This is the third time in this work that an
aggregation-order error has produced a plausible but wrong number, and the second time in this same file's lineage.

## What this means for the submission status

| item | before this run | now |
|---|---|---|
| `compute_fitness.py` written | yes | yes |
| runs end to end on real assays | no | **yes, three assays** |
| reproduces the released numbers | — | **within 0.006 to 0.017, not exactly** |
| Dockerfile, model card, feature shipping | no | no |

**The wrapper is a working predictor and a faithful description of the method. It is not yet a verified reproduction**, and
the model card must not claim that it reproduces 0.663235 until the residual is closed.

## How to close it

1. Add a seed argument and average three passes, matching the artefact.
2. Port the per-fold ridge selection from the experiment rather than fixing 0.3.
3. Diff the candidate subset list against `amk_select.py`.
4. Re-run these three assays plus two of the smallest; the residual should fall below seed noise (about 0.003) on every one.

If it does not, the honest conclusion is that the released numbers came from a configuration the wrapper does not fully
describe — and that would need saying before any submission.

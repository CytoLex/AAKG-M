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

## CORRECTION: the residual was a comparison error, and the wrapper is much closer than reported

The artefact is one row per (assay, split scheme, **fold**), and `verify_wrapper.py` compared the wrapper's fold-mean against
`iloc[0]` — a single fold. Re-measured against the fold mean, which is the comparable quantity:

| assay | wrapper | artefact fold mean | difference | previously reported |
|---|---:|---:|---:|---:|
| SR43C_ARATH | 0.941337 | 0.933535 | **+0.0078** | −0.0030 |
| FKBP3_HUMAN | 0.878531 | 0.868336 | **+0.0102** | +0.0122 |
| KKA2_KLEPN | 0.809636 | 0.809931 | **−0.0003** | −0.0179 |

**KKA2 matches to 0.0003.** The 0.018 residual that was invariant to all three fixes was invariant because no fix could have
affected it — it was a comparison against the wrong row. **The invariance was the clue and I treated it as an unexplained
anomaly for a round of work.**

Signs are now mixed and one is inside seed noise, which is what single-seed against three-seed averaging looks like.

## What this changes about the verification status

The wrapper compares favourably on all three assays: **−0.0003, +0.0078, +0.0102**. Two of the three are still above seed
noise (0.0029), so it is not an exact reproduction — but the systematic deficit is gone and the largest unexplained outlier is
resolved as a documentation error rather than a method discrepancy.

## After the three fixes the bias disappears but the verification does not pass


The candidate list was missing five subsets, the ridge was fixed rather than selected per fold, and only one inner-split seed
was averaged. All three are now fixed and the same three assays rerun:

| assay | wrapper | released | difference | before the fixes |
|---|---:|---:|---:|---:|
| SR43C_ARATH | 0.941337 | 0.944352 | **−0.0030** | −0.0081 |
| FKBP3_HUMAN | 0.878531 | 0.866373 | **+0.0122** | −0.0056 |
| KKA2_KLEPN | 0.809636 | 0.827503 | **−0.0179** | −0.0171 |

**The systematic downward bias is gone** — one assay is now within seed noise at −0.003, and the signs are mixed. That is
progress and it is not a pass. Two of three remain outside what seed variation explains, and the largest assay is unchanged
at −0.018 through both fixes, which suggests its residual has a different cause.

**The differences are now bidirectional, which is more consistent with configuration variance than with a bug** — but
"consistent with" is not "shown to be", and I have not identified the remaining cause.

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
| reproduces the released numbers | — | **within ±0.018, signs mixed, one of three inside seed noise** |
| Dockerfile, model card, feature shipping | no | no |

**The wrapper is a working predictor and a faithful description of the method. It is not yet a verified reproduction**, and
the model card must not claim that it reproduces 0.663235 until the residual is closed.

## How to close it

1. Add a seed argument and average three passes, matching the artefact.
2. Port the per-fold ridge selection from the experiment rather than fixing 0.3.
3. Diff the candidate subset list against `amk_select.py`.
4. Re-run these three assays plus two of the smallest; the residual should fall below seed noise (about 0.003) on every one.
   **Steps 1-3 are done; the residual is now −0.003 / +0.012 / −0.018. KKA2's is invariant to the fixes, so look there
   first** — it is the largest assay at 4960 variants, and the position split inside a fold behaves differently at that size.

If it does not, the honest conclusion is that the released numbers came from a configuration the wrapper does not fully
describe — and that would need saying before any submission.

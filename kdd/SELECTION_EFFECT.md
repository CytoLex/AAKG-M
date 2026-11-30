# The shipped expert was never selected on the metric the paper reports

The training loop in `esm_ladder.py` runs a fixed 30 epochs per fold, with no validation split. Whatever the epoch-30
weights score is what ships. Nothing in the pipeline ever chooses a model by Spearman, which is the metric every table
in the paper reports.

Adding an inner validation slice inside each training fold, tracking Spearman on it every epoch, keeping the best state
and predicting the held-out fold with it, produces the largest single gain measured anywhere in this project.

## Result

211 assays, category-balanced aggregate, one seed:

| configuration | score | vs control |
|---|---:|---:|
| fixed 30 epochs (what the pipeline does) | 0.5027 | — |
| **selected on held-out Spearman** | **0.5528** | **+0.0501** |
| rank-warped target, fixed epochs | 0.5166 | +0.0139 |
| **rank-warped target + selection** | **0.5624** | **+0.0597** |
| l4 + rank target + selection | 0.5611 | +0.0584 |

**Selection is worth four times the rank-warped target, and the two compose.** +0.0597 from two changes that require no
new data, no new features and no architectural work.

## Why this matters more than the size of the number

For five earlier attempts the pattern was that a newly trained expert could not approach the shipped encoder, and the
conclusion drawn was that the feature family was exhausted. That conclusion was partly an artefact of the training
procedure: the comparison trained every candidate with a schedule that leaves about 0.05 on the table, then compared it
against an encoder built by a longer development path.

**A standalone model on the weaker l3 feature set now reaches 0.5624** — within 0.002 of what `combo_nbhd_plus` needed
pool distillation and four-seed averaging to reach (0.5605), and it does so with no distillation at all. The
"non-ensemble" path looks materially better than the last estimate, and the estimate was wrong for a boring reason.

## What it implies for the paper

The shipped encoder's score was produced by the same fixed schedule. If the same selection gain carries to the strong
variant, the encoder's standalone score moves and so does everything downstream of it. That is being measured now.

Two consequences either way:

1. **If the gain carries**, the paper's §4 numbers are conservative and the expert lever is larger than reported.
2. **If it does not carry**, that is worth knowing too: it would mean the strong variant happens to be insensitive to
   the stopping point, and the small variants were undertrained rather than the representation being weak.

Either answer changes how §4's ablations should be read, because every one of them was trained the same way.

## Method

`headroom/patch_rank_select.py` performs the patch; `headroom/run_select_sweep.sh` runs the sweep. The validation slice
is 20% of each training fold, taken with a seed derived from the fold index so it is not shared with the shuffle used
for batching. The held-out fold is untouched, so the reported score remains out-of-fold.

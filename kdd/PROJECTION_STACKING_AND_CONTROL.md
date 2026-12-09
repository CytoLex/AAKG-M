# The projection's two controls: supervision is real, and it does not stack

Two questions were run together on 212 assays, five configurations, identical folds.

| configuration | official aggregate |
|---|---:|
| `seq + evo` | 0.733810 |
| `seq + evo + rnd` (untrained projection, same width) | 0.736270 |
| `seq + evo + adapt` (trained projection) | 0.741457 |
| `main + seq + evo` | 0.760690 |
| **`main + seq + evo + adapt`** | **0.761152** |

## ① Supervision is doing most of the work

| comparison | paired difference | 95% interval | assays won |
|---|---:|---|---:|
| trained projection − base | **+0.007609** | [+0.006626, +0.008592] | 189 / 212 |
| **untrained projection − base** | **+0.002173** | [+0.001635, +0.002711] | 160 / 212 |

**A projection that was never trained, with the same architecture and the same output width, still helps by +0.0022.** So part of the gain is
geometrical: any second distance over the per-site embedding adds a little.

**But the trained one is worth 3.5 times the untrained one, and the +0.0054 difference is many standard errors wide.** **71% of the gain is
supervision**, and the control does what a control is supposed to do: it does not reproduce the effect, it partitions it.

## ② It does not stack, and that is the more important result

**Add the ESM-C per-residue block — the one the reported method is built on — and the projection's contribution collapses:**

| base | projection adds |
|---|---:|
| `seq + evo` | **+0.007609** |
| `main + seq + evo` | **+0.000506** [−0.000006, +0.001017], 110 / 212 |

**A factor of fifteen.** The interval on the stronger base barely excludes zero, and 110 of 212 is a coin flip.

**So the projection was not adding information the method lacked; it was substituting for information the main block already provides.** On a
two-block base that lacks the per-residue view, a cross-assay trained projection recovers part of what the per-residue view would have
contributed. **On a base that has it, there is nothing left for the projection to recover.**

**That is the same structure as every other result in this project**: the information axis pays *until the information is there*, and the
per-residue block is a more direct way to put it there than a projection trained across proteins.

## What this does to the improvement path

**The one method candidate with measured support does not survive its own stacking test.** The honest conclusion:

| proposal | verdict |
|---|---|
| kernel averaging, then one fit | **ties the ensemble** — real structural improvement, already measured |
| joint rather than additive construction | −0.001 to −0.003, rejected |
| adaptation freedom at any budget | 59 of 60 cells negative, rejected |
| encoder trained through the exact solver | +0.0017, not established |
| **cross-assay projection as a fixed kernel term** | **+0.0076 on a weak base, +0.0005 on the reported base** — **does not stack** |

**What is left is the structural improvement**: a single jointly fitted read-out on the averaged kernel matches the five-model average and
beats a single configuration by +0.004 with 163 of 212 won. **That is not a gain in score, it is a gain in what the method *is*** — one
predictor instead of five, at no cost.

## The paper's claim, final form

**No component added to this method improves it.** The measured facts are:

- **the representation is where the score is**: per-residue +0.040, evolutionary +0.0123, structural +0.0069;
- **every fitted quantity is between −0.002 and +0.002**, measured four independent ways;
- **the one learned representation that helps is a substitute, not an addition** — it recovers what a stronger base already has, worth
  +0.0076 without that base and +0.0005 with it;
- **and the method can be made a single predictor at no cost in score.**

**That is a paper about what governs this class of model, established by controls that partition effects rather than by a leaderboard** — which
is what the call asks for and what four weeks of measurement actually supports.

# The method story: what it is now, what the measurements say it should be, and where it is thin

## What the draft says

**A components table.** Block, content, required-or-optional, with two sentences on the prior mean and the identity terms. **There is no
claim sentence anywhere in the method section** — a reader finishes it knowing what the parts are and not why this and not something
else.

That was defensible when the parts were assumptions. **It is not defensible now that every part has been measured**, because the
measurements point at a single idea the draft never states.

## The story the data supports

**Two ideas, and they are the same idea.**

**① Resolution.** Reading the frozen model **per-residue** rather than as one pooled vector is worth **+0.040** — thirty times the
combination rule (+0.0013) and more than every other clause combined. In the other direction, **cutting the same representation into
many small blocks costs 0.037**, monotonically in the number of pieces, because each sub-kernel resolves fewer distance levels.

**Both are statements about the resolution at which the model is read**: one raises it at the input, the other lowers it in the kernel.
**The largest gain and the largest loss in this entire work come from the same knob, pushed in opposite directions.**

**② Decisions, not estimation.** The method's hyperparameters are chosen from a **fixed candidate set** and its prediction averages the
top few. Every attempt to **estimate** a continuous quantity instead — block weights, a metric, an adapter, a per-assay direction —
either returns nothing or loses. And the sharpest version of that: **estimating the block weights is free** (+0.0003 to +0.0015), so
the reason to fix them is not that estimating them is dangerous, **it is that it buys nothing.**

**Put together**: *a fitness predictor is limited by the resolution at which it reads the model, and the right way to exploit that
resolution is a small number of discrete choices from a fixed pool — not continuous estimation, and not more machinery.*

## Why that story is worth telling

**It explains the field's two habits as misallocations rather than as wrong ideas.** Ensembling assumes more experts add information and
adaptation assumes more fitting extracts it. **Both spend the effort on the pool; the measurements say the pool is fine and the reading
is not.** A per-assay oracle bounds any weighting of the fixed pool at 42% of the expert lever — **no reweighting can recover what reading
per-residue recovers for free.**

**And it is falsifiable, which the current draft is not.** The story predicts: raising resolution helps, lowering it hurts, estimating
continuous quantities returns nothing. **All three were tested and all three held.**

## Where the story is thin, stated plainly

**① It is a story about declining to add things.** Every clause of the method is "we did not." **A reader can fairly ask what was
built.** What was built is the reading — the per-residue assembly and its neighbourhood structure, worth +0.040 — **and a paper that
says so plainly is stronger than one that dresses a table as a construction.**

**② The performance claim is small.** 0.663235 against 0.657028, **interval containing zero.** The story cannot carry the result; **the
result has to be reported as a lead and the story has to stand on its own measurements**, which is why the ledger of thirteen clauses
matters more here than a headline number would.

**③ The resolution principle is measured at two points, not swept.** +0.040 for raising it and −0.037 for lowering it, with the
length-scale sweep showing the kernel is flat within a factor of two. **That is two points and a plateau, not a curve.** Calling it a
"principle" is a claim about generality that two points do not establish.

## What to write, concretely

**One sentence in the method section, before the table**, saying what the method is *for*:

> The design follows from one measurement: what a predictor may see matters and how that information is adapted does not. Reading a
> frozen language model per-residue rather than as a pooled vector is worth 0.040 inside an otherwise identical kernel and trains
> nothing, while every learned component tried here returns between −0.0016 and −0.064 and estimating the block weights is neutral.
> Everything below is that reading plus the smallest number of fixed choices needed to use it.

**Then the table is evidence rather than inventory**, and the thirteen rows are the proof of the sentence rather than a listing of
parts.

**And in the discussion, one paragraph on the two-direction result**: that the same knob costs 0.037 one way and pays 0.040 the other is
the closest thing this work has to a mechanism, and it is the part most likely to transfer to another frozen-model predictor.

## The honest summary

**The method is better than its description.** Its parts are unremarkable and its story — read at higher resolution, decide rather than
estimate, add nothing else — is stated nowhere and supported everywhere. **The fix is one paragraph, and it is the highest-value edit left
in the paper.**

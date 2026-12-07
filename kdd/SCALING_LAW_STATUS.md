# The scaling-law experiment: where it stands

The experiment is the answer to the desk-reject clause, so its status matters.

## What it measures

Whether "how much model an assay supports" is a function of how many labels it has. Between assays, the gain from the
structural and second-sequence blocks against the fold's training size. Within assays, the same gain with the training labels
truncated to 25, 50 and 100 per cent, which varies $n$ under the assay's own conditions.

## How it has gone, honestly

**Run 1 (GPU)**: seven assays scored, then `CUDA error: an illegal memory access` on every assay after. One assay's mutated
positions exceeded its structural asset's length and did an out-of-bounds index; **a CUDA illegal access poisons the whole
context, so the seven successes were simply the assays processed before the first crash.** The seven showed the predicted
direction — $\rho$ between training size and the gain rising from $+0.357$ at 25\% of labels to $+0.643$ at 100\% — and seven
assays measured under a broken run is not evidence.

**Run 2 (GPU, bounds check added)**: still seven assays, same numbers, failing now on a device mismatch. **The bounds check
addressed a symptom that was not the operative one.**

**Run 3 (CPU, in progress)**: rebuilt to run on CPU, where the kernels are a thousand squared and fast enough, and where one bad
assay cannot poison anything. **This is the run that will produce a usable number**, and it is slower than the GPU attempts.

## What must be true before this becomes a claim

- **More than seven assays.** Anything under about fifty cannot distinguish the law from noise.
- **The within-assay curve, not only the between-assay one.** The truncation curve is the controlled test: same assay, same
  folds, only $n$ varies.
- **The sign of the gain itself.** The seven-assay sample showed the full block set beating the base by only $+0.0010$ at full
  labels, which is far below the $+0.0122$ the structural block is worth in the main ablation. **Either those seven assays are
  unrepresentative or something in this harness differs from the main pipeline**, and that must be resolved before the numbers
  are quoted.

## What this means for the paper

**The paper currently does not contain the law**, and it should not until this runs clean. What it contains is the qualitative
version, which is defensible on its own: eleven measured additions, three established, two exactly zero, six neutral or
negative, with a monotone-in-capacity pattern.

**The law would upgrade that from a description to a prediction**, which is what the desk-reject clause asks for. **Until then the
paper's position is the qualitative one, and the honest cover-letter sentence is the one already written** — that the finding is
about a method class, not about proteins.

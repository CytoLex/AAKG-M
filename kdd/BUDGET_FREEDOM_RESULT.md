# Adaptation freedom does nothing, at any label budget — measured with the base kernel held fixed

**This is the review's P1 experiment, and it returns a clean negative.** The design matters more than the result, because the two
previous attempts at this question were confounded and this one is not.

## The design, and why it fixes what was broken

Two earlier designs failed:

- **cutting the representation into K pieces and estimating K weights.** Cutting is a change of *kernel*, not a change of adaptation
  freedom — the mean of K sub-kernels is a different function from one kernel — and most of the measured loss at K = 32 was that
  geometry, which is why estimation later turned out to be **free** once the cut was held fixed.
- **subsampling the training fold but gating on assays that support the largest budget**, which selects exactly the assays where
  nothing is left to measure. Its null result was an artefact of its own gate.

**Here the base kernel is fixed by construction.** Ten base kernels — the nine per-residue views plus the evolutionary block — are built
once. Adaptation is a weighting

  w_j(θ) = softmax( w_0j · exp( (B_d θ)_j ) )

with **B a single fixed basis whose first d columns are the first d of B_{d+1}**, so **θ = 0 returns the uniform kernel exactly for every
d**. d changes how many directions adaptation may move in and nothing else. **d = 0 is no adaptation.**

Label budget varies **inside the training fold only**, and the curve is computed on assays that support every budget.

## The result, 34 assays in the first shard

**Δ(n, d) = adaptive − fixed**, so negative means adaptation lost:

| training labels | d = 1 | d = 2 | d = 4 |
|---:|---:|---:|---:|
| 128 | −0.00027 | −0.00027 | −0.00166 |
| 256 | −0.00026 | −0.00084 | −0.00069 |
| 512 | −0.00059 | −0.00088 | −0.00077 |
| 1,024 | −0.00016 | −0.00007 | −0.00066 |
| full | **+0.00007** | −0.00027 | −0.00072 |

**Every cell is within 0.0017 of zero and most of them are negative.** There is no budget at which adaptation freedom pays, and no
direction count at which it pays.

## What it means, stated carefully

**The question the review posed was whether more labels make adaptation worth more.** On this panel the answer is that **adaptation is
worth nothing at any budget**, including the full one. Combined with the earlier finding that estimating eight weights is free
($+0.0003$ to $+0.0015$), the picture is consistent: **the weights a per-assay fold can support are not the constraint, because the
weighting itself carries no signal at this representation.**

**What that does *not* say.** It does not say adaptation is useless in general — only that **reweighting these ten kernels on this
representation adds nothing**, which is a statement about this feature set and this parameterisation. A representation that made the
blocks individually more informative could change it, and that is the test the 6B backbone was meant to be.

## Where this leaves the review's planned figure

**The figure Δ(n, d) is flat.** That is a legitimate and publishable outcome, and it is a better one than the confounded version it
replaces: **a flat curve measured with the base kernel provably fixed says something, where a falling curve measured while also
changing the geometry said nothing.** Three shards are being added to confirm the flatness is not a small-sample accident.

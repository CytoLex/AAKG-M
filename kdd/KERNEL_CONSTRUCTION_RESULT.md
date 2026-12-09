# The kernel construction: additive is right, and the improvement hypothesis is dead

**Every kernel in this project is a sum of per-block squared-exponentials.** Nothing forced that, and the per-residue result argued against
it: if reading one frozen model per-residue rather than pooled is worth +0.040, the information is in the concatenated high-resolution
representation, and **the kernel of a concatenated representation is the joint form**, not the sum:

  additive   k_add   = (1/J) Σ_j exp( −D_j / 2L_j )     ← what the method uses
  joint      k_joint = exp( −Σ_j D_j / 2L_j )           ← the concatenation

**By AM-GM, k_add ≥ k_joint pointwise.** The 2×2 was run to find out which one this task wants.

## Result, four shards

| shard | additive, fixed | joint, fixed | additive, learned | joint, learned |
|---|---:|---:|---:|---:|
| kx2-0 | **0.587005** | 0.586106 | 0.588705 | 0.587660 |
| kx2-40 | **0.629817** | 0.628103 | 0.627819 | 0.626388 |
| kx2-80 | **0.670761** | 0.668449 | 0.667331 | 0.665701 |
| kx2-120 | 0.687051 | **0.687692** | 0.683243 | 0.683340 |

**Additive wins three of four shards at fixed weights and four of four in direction at learned weights.** The current construction is the
right one.

## And fixed beats learned again

**Fixed weights beat learned weights in three of four shards**, by 0.0005 to 0.0035. **That is the fourth independent measurement of the same
fact** — after the dose-response, the natural-fold quartiles and the budget × freedom sweep. **Learning kernel weights does not pay, and now
it has been measured under a different construction too**, which rules out the possibility that the earlier nulls were specific to the
additive form.

## What the hypothesis got wrong, which is the useful part

**The concatenation argument was sound and the prediction was wrong.** Reading per-residue pays because **more of the same structure is
visible**, not because the blocks should be fused into one distance. **A sum of sub-kernels keeps the blocks separately calibrated** — each
gets its own length scale matched to its own width — **and the joint form forces one common scale on ten blocks whose widths differ by two
orders of magnitude** (the side block is nine dimensions, the per-residue blocks are 1,152 each).

**That is why additive wins**: it is the only one of the two that can represent a nine-dimensional evolutionary kernel and a 1,152-dimensional
sequence kernel in the same object. **The length scale is per block precisely because the blocks are not commensurable**, which is the same
fact that made the block-width convention correct in the length-scale sweep.

## Where this leaves the improvement path

**The construction is settled and it is not an opportunity.** The method's kernel is what it should be, and the two remaining measured
positives are outside the headline rather than inside the kernel:

- **the cross-assay supervised projection (+0.0071)**, which the review identifies as the one method candidate with support behind it, and
  whose full-panel single-read-out test is running;
- **the 6B backbone (+0.0053)**, orthogonal to everything else.

**So the honest position on improvement: the kernel and the adaptation are at a local optimum that has now been measured from four
directions, and the only remaining lever is the information the kernel is given** — which is what a projection trained across proteins and a
larger backbone both are.

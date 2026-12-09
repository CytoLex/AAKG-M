# The projection as a fixed kernel term, on the full panel, with one read-out: +0.0076

**This is the measurement the review identified as the single most valuable one, and it reproduces.** The cross-assay supervised
projection, added as a fixed kernel term with a single jointly fitted read-out, on 212 assays:

| configuration | official aggregate | assays |
|---|---:|---:|
| `seq + evo` | 0.733810 | 212 |
| **`seq + evo + adapt`** | **0.741415** | 212 |
| **increment** | **+0.007605** | |

**It reproduces the +0.0071 measured earlier on 208 assays, and extends it to the full 212.** The configuration is the one the evidence
prescribes: the projection is **forced into the kernel**, not offered to the per-assay selection — which is precisely where this component
failed before, returning nothing when it had to be selected.

## What it does and does not establish

**Establishes**: a representation trained on the labelled variants of other assays, frozen and used as a kernel block, is worth
**+0.0076** on the full panel under a single read-out. **That is larger than every fitted component measured in this project combined**
(−0.002 to +0.002), and it is the same order as the structural block (+0.0069).

**Does not establish**: that it stacks onto the reported method. **The base here is two blocks — sequence and evolutionary — not the four-block
reported configuration at 0.663235.** A linear stack would put the method near **0.671**, but the increment was measured over a weaker base and
**stacking has not been tested.**

**And it does not establish that the projection beats a random projection of the same width**, which is the control that would show the
*supervision* is doing the work rather than the added distance geometry. **That control is the next run, not a caveat that can be argued
away.**

## Why this is the method improvement, where four others were not

**Four things were tried this round and none helped**: the joint rather than additive kernel construction (−0.001 to −0.003), adaptation
freedom at any label budget (59 of 60 cells negative), an encoder trained through the exact solver (+0.0017, not established), and any
reweighting of the ten base kernels (free to estimate, free to leave out).

**Every one of those changed how the kernel uses what it has. This one changes what the kernel is given**, and it is the only kind of change
that has ever worked in this project: +0.040 for per-residue reading, +0.0123 for the evolutionary block, +0.0069 for structure, and now
+0.0076 for a representation learned across proteins.

## The coherent conclusion the four negatives and this positive support

> **What a protein-fitness predictor extracts from a few hundred labels is set by what its kernel is given to see, not by how much it fits.**
> Reading one frozen model per residue rather than pooled is worth forty times the kernel-construction choice; a representation trained across
> proteins and frozen is worth +0.0076; and **every fitted quantity measured here — weights, directions, an encoder trained through the exact
> solver — is worth between −0.002 and +0.002.**

**That is a smaller claim than the draft has been making and a more defensible one**, and the projection result is what turns it from an
observation about failures into a prescription: **the way to improve this class of model is to change what it is given, and the cheapest such
change with measured support is a projection trained on other assays' labels.**

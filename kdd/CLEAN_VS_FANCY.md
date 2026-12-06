# Cleaner yes, fancier no — and the nine blocks turn out to be a weighting

The question was whether the method can be made cleaner or fancier. The campaign has a direct answer to the second and a new
measurement for the first.

## Fancier: no, and this is the most settled finding in the project

Every component that was added, learned or selected has been measured:

| attempt | supervision | result |
|---|---|---:|
| per-assay context-conditioned adapter | a few thousand variants | **−0.0016** |
| cross-assay linear probe as a prior mean | ~580,000 variants | **−0.0082** |
| **cross-assay contrastive projection** | **123,114 variants, ten million parameters** | **−0.0636** |
| adapted projection offered to the selection | same | **−0.0006 and −0.0009, two shards** |
| distillation, rank selection, residual targets | earlier campaign | all ≤ 0 |

**Every one is negative, and the most heavily supervised is the most negative.** A model limited by capacity would show the
opposite. Adding sophistication to this method is the one direction the data has rejected with consistency.

## Cleaner: two measurements, one of which found something unexpected

**Dropping the side block costs 0.012.** The LLR plus eight MSA statistics earn their keep and should stay.

**Dropping the three redundant blocks costs 0.0038** — and the reason is not redundancy at all.

### The nine blocks are six views plus a weight

The identification established that chunks 1, 2 and 8 are all the **windowed difference**. The main block is a concatenation
and the kernel uses Euclidean distance over it, so **that view enters the distance three times**. The "duplicates" are not
sloppiness: they are an implicit threefold weight on the one view that carries the change rather than the state.

**Which is a much better description than "nine blocks of 1,152 dimensions"**, and it costs nothing to adopt:

> The representation is six views of the final hidden state — wild-type, mutant and difference at the mutated position, and
> the same three averaged over a ±8 window — concatenated with the windowed difference counted three times.

**That sentence is the method**, it is exactly what the code does, and it is more informative than the current description
because it says *which* view is emphasised.

### The optional simplification

Six blocks with an explicit weight on the delta view would be equivalent and cleaner in code. **The weight would then have to
be chosen rather than inherited**, and 0.0038 is roughly the value of the current 3× — so the simplified version could recover
it or could lose it. **Worth one run if the code cleanliness matters; not worth it if the score does.**

## What "clean" should actually mean for this paper

Three proposals, in order of value:

1. **Describe the representation as six views with a stated weight** instead of nine anonymous blocks. Free, strictly more
   informative, and it makes the recovery reproducible by a reader.
2. **State which block does what**: per-residue +0.040, structural +0.0069, side block +0.012, the delta weight +0.0038.
   Those four numbers are the whole method.
3. **Isolate the selection over block subsets — and expect it to matter.** It is the last piece of machinery whose
   contribution has not been measured directly, and it is the most complex part of the pipeline.

   **I speculated in the previous version of this note that it was "the most likely to be replaced by a fixed choice". The
   first evidence says the opposite.** This round's own ablation, with fixed blocks and a ridge selected from four values,
   reaches **0.646241**; the full method with block-subset selection and top-5 rank averaging reaches **0.663235**. That is a
   gap of **+0.017** in favour of the selection.

   **The comparison is not clean** — 208 assays against 217, and two different pipelines — so the figure is an upper bound on
   the selection's worth rather than a measurement of it. But it points the opposite way from my speculation, and the
   speculation was reasoning from a general pattern instead of from the number sitting in the same file. **That is the same
   mistake this campaign has had to correct repeatedly: reaching for a story instead of reading the measurement beside it.**

   **So the honest position on cleanliness is narrower than the paragraph above implies**: the representation description can
   be improved for free, but the selection machinery should be kept unless a direct comparison shows a fixed configuration
   matching it — and the first indirect evidence says it will not.

## The honest framing

**The method is already clean in a way that is easy to miss: it is one frozen representation, one side block, one ridge, and
one number of dimensions.** It is not fancy and cannot be made fancy without losing score.

**What it needs is not more machinery but a better description of the machinery it has** — six views, a stated weight, four
numbered contributions. **That is the work that would make it look as simple as it is.**

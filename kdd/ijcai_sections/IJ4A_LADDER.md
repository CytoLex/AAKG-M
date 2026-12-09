Every clause of that description is an ablation rather than a design choice:

| clause | effect | status |
|---|---:|---|
| per-residue instead of mean-pooled embeddings | $+0.040$ | established |
| structural block with neighbourhood | $+0.0122$ [$+0.0044$, $+0.0127$] | established |
| deleting the two identity terms | $+0.0130$ | established, shard-consistent |
| per-assay block selection | $+0.0027$ [$+0.0003$, $+0.0050$] | established |
| reusing structural assets for 28 assays | $+0.0034$ | established |
| top-five averaging over the selected candidates | $+0.0053$ | sign-consistent across shards |
| LLR mean arm over a constant | $+0.0007$ | neutral |
| mean-pooled representation as a further candidate | $+0.0001$ | **exactly zero** |
| global distance profile as a further candidate | $-0.0000$ | **exactly zero** |
| arithmetic mean of the blocks rather than their geometric mean | $+0.0013$ | four shards, four of four |
| length scale at the block width rather than $\pm$ a factor of two | $+0.0013$ to $+0.0030$ | peak at the convention, five multipliers |
| weighting a few large blocks, and learning the weights at all | $0.037$ cost to cut; weights free | free to learn, costly to cut |

**The zeros and the small rows belong in the table.** A table in which every row is large is a table that was curated. Four rows
here are near zero or actively harmful, and they carry the same argument as the large ones:

**Learning the block weights is free** --- $+0.0003$ to $+0.0015$ across four shards, slightly positive rather than slightly negative.
The weights are not harmful to learn; they are pointless to learn, which is why the method fixes them and removes the machinery at no
cost. **And cutting the representation into many small blocks is the one clause that is wrong to do**: the score falls monotonically in
the number of pieces, $0.037$ from one to thirty-two across ten of ten shards. **A method can be worse for what it splits than for what
it fits**, and that is the distinction the next section needs.

**The averaging carries more than the headline lead, and must be named correctly.** The reported prediction averages the rank
predictions of five candidate configurations, each of which fits its **own** kernel-ridge readout. **That is model averaging at the
prediction level** --- an ensemble in the ordinary sense --- and an earlier draft of this section called it hyperparameter
marginalisation, which it is not: marginalisation would place a prior over the configuration and fit one posterior, not fit five and
average their outputs. **The honest statement is that the method is an ensemble of five closed-form predictors that differ in which
blocks they use.**

**The size of that step is the reason the distinction matters.** The single-configuration result is $0.655548$ against $0.662859$
for the averaged version on the same shards --- **a gap of $0.007687$, which is larger than the $0.006206$ the method leads Kermut
by.** Configuration averaging is therefore not a detail of the method, it is the source of the advantage, and the paper reports both
numbers side by side wherever the headline appears.

**The candidate set is at a local optimum.** Pruning it to the seven subsets containing only established blocks costs $0.0028$;
enumerating all two-to-five-element subsets costs $0.0029$ and $0.0074$ on the two shards that reported. **Neither a principled
pruning nor a principled expansion improves on the set that was assembled by adding blocks as they were measured** — which is
itself evidence that the length of the list, not the identity of its members, is what the averaging is using.

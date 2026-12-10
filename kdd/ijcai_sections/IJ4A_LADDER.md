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
| mean-pooled representation as a further candidate | $+0.0001$ | indistinguishable from zero |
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

**Averaging the kernels instead of the predictions was tried, and it is worse.** The alternative formulation averages the selected
kernels and fits one read-out, $k = \frac1J\sum_j k_j + \eta k_{\text{proj}}$ with a single Cholesky solve. **On the full candidate set it
reaches $0.664684$ against $0.664239$ for the five-model average --- a paired difference of $-0.000475$, winning only 88 of 217 assays at
$p = 0.0247$.**

**So the ensemble is not incidental, it is necessary**, and the paper should say so rather than defend it reluctantly. Averaging five
fitted predictors is measurably better than any single fit over the same information: the kernel average loses by $0.0005$, three-candidate
averaging by $0.0012$, and fitting one configuration by $0.0067$.

**A restricted candidate set gave the opposite answer** and nearly put a false claim in this section: on five candidates the kernel average
led by $+0.0024$ with 131 of 217 won. **The advantage inverted at full width**, which is the reason the comparison has to be run on the
candidate set the paper actually uses.

**The candidate set is at a local optimum.** Pruning it to the seven subsets containing only established blocks costs $0.0028$;
enumerating all two-to-five-element subsets costs $0.0029$ and $0.0074$ on the two shards that reported. **Neither a principled
pruning nor a principled expansion improves on the set that was assembled by adding blocks as they were measured** — which is
itself evidence that the length of the list, not the identity of its members, is what the averaging is using.

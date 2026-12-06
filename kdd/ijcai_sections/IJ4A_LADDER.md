Every clause of that description is an ablation rather than a design choice:

| clause | effect | status |
|---|---:|---|
| per-residue instead of mean-pooled embeddings | $+0.040$ | established |
| structural block with neighbourhood | $+0.0122$ \ [$+0.0044$, $+0.0127$] | established |
| deleting the two identity terms | $+0.0130$ | established, shard-consistent |
| per-assay block selection | $+0.0027$ \ [$+0.0003$, $+0.0050$] | established |
| reusing structural assets for 28 assays | $+0.0034$ | established |
| top-five averaging over the selected candidates | $+0.0053$ | sign-consistent across shards |
| LLR mean arm over a constant | $+0.0007$ | neutral |
| mean-pooled representation as a further candidate | $+0.0001$ | **exactly zero** |
| global distance profile as a further candidate | $-0.0000$ | **exactly zero** |

**The last two rows belong in the table.** A table in which every row is large is a table that was curated, and the two zeros
are the first evidence for the mechanism the next section establishes: adding information to this kernel has stopped paying
because it has nothing left to give at this sample size.

**The averaging is worth stating plainly, because a reviewer will ask.** The reported prediction averages the top five
candidate configurations. That is **hyperparameter marginalisation, not an ensemble of trained models**: every candidate is the
same closed-form estimator at a different setting of one discrete hyperparameter, nothing is trained, and the averaging exists
to hedge the inner cross-validation's own noise at this sample size. **For transparency the single-configuration result is
$0.655548$, which is below Kermut.** The lead depends on that step, and both numbers belong beside each other.

**The candidate set is at a local optimum.** Pruning it to the seven subsets containing only established blocks costs $0.0028$;
enumerating all two-to-five-element subsets costs $0.0029$ and $0.0074$ on the two shards that reported. **Neither a principled
pruning nor a principled expansion improves on the set that was assembled by adding blocks as they were measured** — which is
itself evidence that the length of the list, not the identity of its members, is what the averaging is using.

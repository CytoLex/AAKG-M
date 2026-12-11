# Where the project stands

## The paper

**Eight pages, seven of body, references from the top of page eight, no literal markup, every headline number verified present.** The
current draft is `latex_ijcai/AAKG_IJCAI_draft.pdf`, built from eight section files and a fixed preamble.

**What changed in this span is the argument in §6, not the method.** The section used to support "an aggregate rank correlation is not a
deployment specification" with a category spread. It now supports it with a decomposition and a direct comparison:

| claim | evidence |
|---|---|
| the aggregate measures one of two capabilities | **0.7528 between positions against 0.4613 within one**, better at the former in 205 of 206 assays |
| which capability a buyer gets | a ten-candidate shortlist is **+1.0357 standard deviations above random**, half of it high-effect against an eighth |
| whether switching to this method is worth it | ahead of the published baseline at every budget, **+0.0207 at $p=0.0213$, +0.0180 at $p=0.0037$, +0.0137 at $p=0.0006$** |

**The last row is the only comparison in the paper that is positive, significant and on a quantity someone spends money on.** Everything
else is Spearman, where the lead is $+0.0062$ with an interval spanning zero.

## What was corrected late, and it matters more than the additions

**The abstract carried a falsified claim.** It said the kernel-averaged single read-out "replaces" the five-predictor average at $+0.0024$
with 131 of 217 assays --- the result from a five-candidate subset that the full candidate set reversed to $-0.000475$ with 88 of 217. **The
most-read sentence in the paper was the one version of the finding that did not survive**, and it survived because I was grepping the section
files for stale numbers and the abstract lives in the preamble, outside them.

**It is replaced with the two results that are positive and at panel coverage**, and the inversion is documented in §4 rather than hidden.

## What is settled

**The method is saturated and the lead is small.** $0.663235$ against $0.657028$, interval $[-0.005775, +0.014368]$, 134 of 217 assays won,
**and the configuration averaging contributes more ($0.007687$) than the entire lead**. The independently rebuildable version reaches
$0.654535$, which is **below the baseline**.

**The cross-assay component is real and small.** $+0.001479$ with 130 of 201 won at $p<0.0001$ after 12 epochs of training against the
estimator itself --- and $76\%$ larger than the 3-epoch value, so the first measurement was an underestimate. **Its first principal
component captures $87\%$ of it**, so it is mostly a learned scalar prior. Centring it within a site fails outright at $-0.001150$.

**The ensemble is necessary.** Averaging the kernels and fitting once is worse by $0.000475$ at full width.

**The container cannot reproduce the feature, and that is now demonstrated.** The ESM-C 600M checkpoint was obtained and loads with zero
unassigned tensors; searching all 37 layers at three offsets gives correlations of $0.44$ to $0.51$ that **do not change when the positions
are permuted** and are **higher against the sequence mean than against the real positions**. A per-position feature cannot survive that.
**The block is a learned transformation whose parameters are not in the tree**, so the container reproduces inference and not the feature.

## What is not done

**207 of 217 assays.** The ten missing lack a complete per-variant join. The decomposition is unanimous at 205 of 206 so their absence cannot
invert it, and the coverage is stated wherever the numbers are quoted.

**The structural-versus-supervision $2\times2$.** Never run. It is the experiment that would say whether the factored substitution term's
$+0.0033$ comes from its structure or from its supervision, and it needs a module that was never built.

**The label-budget curve.** `joint_proj.py` supports truncating the support set (`AAKG_TRUNC`) and the analysis was designed, but it was never
executed.

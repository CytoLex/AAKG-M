# The 10,368-dimensional block is not a slice of the checkpoint's hidden states, and that is now shown rather than assumed

## What was done

**The ESM-C 600M checkpoint was obtained** --- 2,300,275,866 bytes, from `EvolutionaryScale/esmc-600m-2024-12`, persisted at
`/inspire/hdd/global_user/tangkezheng-253108540239/esmc_600m.pth`. Both `hf-mirror.com` and `huggingface.co` serve it.

**It now loads exactly**: 368 state tensors, `missing 0, unexpected 0`, after two fixes --- the `esm` package lives at `pkgs/esm` so `pkgs` is
what belongs on `sys.path`, and the checkpoint names the output head `sequence_head` where the model class expects `lm_head`. **The `esm`
package's optional imports (biotite, brotli, the SDK) are bypassed by stubbing two modules, so the transformer runs against torch and
transformers alone.**

## What the regeneration shows

Running the checkpoint on an assay and searching every one of the 37 hidden-state layers at three position offsets for the slice that
reproduces each stored sub-block:

| sub-block | best correlation | layer | offset |
|---:|---:|---:|---:|
| 0 | $+0.4573$ | 21 | +1 |
| 1 | $+0.4584$ | 21 | +1 |
| 2 | $+0.2865$ | 36 | 0 |
| 3 | $+0.4478$ | 22 | +1 |
| 4 | $+0.4422$ | 22 | +1 |
| 5 | $+0.0633$ | 36 | 0 |
| 6 | $+0.4943$ | 20 | +1 |
| 7 | $+0.5070$ | 20 | +1 |
| 8 | $+0.2762$ | 36 | 0 |

**$0.45$ looks like a match to an unwary reader. It is not.**

## The control that settles it

**The same correlation computed with the position assignment permuted is identical to three decimal places**, and **the correlation against
the sequence-mean vector is higher than the per-position one**:

| layer | real | permuted positions | sequence mean |
|---:|---:|---:|---:|
| 20 | $+0.4554$ | **$+0.4554$** | $+0.4746$ |
| 21 | $+0.4573$ | **$+0.4573$** | $+0.4781$ |
| 22 | $+0.4554$ | **$+0.4554$** | $+0.4729$ |

**A per-position feature cannot survive having its positions permuted.** The correlation is a constant, shared-direction component --- what
any mean-like vector has with any other --- and it is **higher** for the sequence mean than for the actual positions.

**A random vector gives $+0.0030$**, so $0.45$ is not noise either; it is a real shared component that carries **no position-specific
information**, which is precisely what the block is supposed to carry.

## Conclusion

**The stored block is not a plain slice of this checkpoint's hidden states at any layer or neighbouring position.** The two explanations that
remain both require code that is not in the tree: a **learned projection** applied to the hidden states, or a **different representation
entirely**.

**This is now a demonstrated negative rather than an assumption about missing files.** The earlier note said the writer script is absent;
this says that even with the weights in hand and the model loading perfectly, the block does not fall out of it.

## What is therefore true about the container

**It can run ESM-C 600M inference.** The checkpoint is correct, loads with zero unassigned tensors, and produces hidden states on GPU. **That
is the part of the container that was in doubt and is now settled.**

**It cannot reproduce the specific 10,368-dimensional block**, because that block is a transformation of the hidden states whose parameters
are not available. **So a container built around this checkpoint would compute a different feature, and the reported numbers would not follow
from it.**

**What that means for the submission**: the release should state this plainly --- the block was produced by a pipeline that applies a learned
transformation to ESM-C hidden states, the transformation is not preserved, and the container reproduces the model's inference but not the
feature. **The alternative is to retrain the block's transformation on the released pipeline, which is a research task rather than an
engineering one.**

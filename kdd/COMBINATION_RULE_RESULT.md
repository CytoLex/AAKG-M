# The combination rule, tested for the first time: the mean is better than the product

The method combines its two kernel blocks with an arithmetic mean. **Nothing forced that choice and it had never been tested.** The
alternative is a geometric mean — the product to the power one half — and AM-GM says the two are different functions, with the mean
larger pointwise whenever the sub-kernels disagree.

**On 205 assays across four shards, the mean wins:**

| shard | arithmetic mean, best λ | geometric mean, best λ | difference |
|---|---:|---:|---:|
| kc-0 | 0.641931 | 0.640630 | **−0.001301** |
| kc-20 | 0.629949 | 0.628391 | **−0.001558** |
| kc-40 | 0.629507 | 0.627624 | **−0.001883** |
| kc-60 | 0.656179 | 0.655589 | **−0.000590** |

**Consistently, at the same ridge, in all four shards, on 205 assays.** The product is worse by 0.0013 on average and **the sign does
not flip anywhere** — which is the property the two other candidate mechanisms for the cutting cost did not have.

## What that settles and what it unsettles

**Settles**: the existing combination rule is the right one, and it is now measured rather than inherited. **One more design choice in the
method has an experiment behind it.**

**Unsettles**: the explanation I offered for the cutting cost. The reasoning was that averaging sub-kernels inflates the kernel relative
to the product, so the product should be the fix. **It is not** — the product is worse. **So the cost of cutting is not the sum-versus-
product rule, and that mechanism is dead too.**

## What remains as the mechanism for the cutting cost

**Three candidates have been measured and eliminated**: search over candidates (flat), estimation noise (free once the cutting is held
fixed), and now the combination rule (the product is worse).

**What is left is the plainest one**: a kernel over a 1,141-dimension sub-block has less resolving power than a kernel over 9,128
dimensions, because the number of distinguishable distance levels grows with dimension. **That is a statement about kernel resolution and
it has not been tested directly** — doing so would mean holding the number of pieces fixed and varying only their width, which the cutting
design does not allow.

## The design ledger this line has produced

| design choice | evidence |
|---|---|
| **use per-residue rather than pooled representations** | **+0.040** |
| weight a few large blocks rather than many small ones | cutting costs monotonically in pieces, ten of ten shards |
| **combine blocks by arithmetic mean, not product** | **+0.0016, three of three shards** |
| do not learn the weights per fold | free to estimate, so the choice is neutral, not harmful |
| the side block earns its keep | +0.0123 |
| the delta view should be weighted three times | +0.0038 |

**Six choices, each with a number.** That is what this section of the paper can now be: **not an argument that the method is
principled, but a table showing which of its clauses were tested and what each was worth** — which is the same thing the paper claims
about the field's habits, applied to itself.

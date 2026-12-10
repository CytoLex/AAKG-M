# The amino-acid identity does not matter: the gain comes from the factored structure

**The control that separates structure from chemistry, and it answers against the mechanistic story I had been telling.**

A fixed random permutation of the amino-acid identity is installed before training: **every parameter stays, the architecture stays, the modulated
difference stays** — only **which amino acid maps to which response vector is destroyed.**

| shard | ordinary projection | structured, true identity | **structured, permuted identity** |
|---|---:|---:|---:|
| pr-0 | 0.613076 | 0.617207 | **0.617924** |
| pr-40 | 0.664573 | 0.672598 | **0.672683** |
| pr-80 | 0.684874 | 0.687063 | **0.687267** |
| pr-120 | 0.669176 | 0.670779 | **0.670587** |
| **mean** | **0.657925** | **0.661912** | **0.662115** |

| comparison | value |
|---|---:|
| structured − ordinary | **+0.003987** |
| **permuted − ordinary** | **+0.004191** |
| **structured − permuted: what the amino-acid identity is worth** | **−0.000204** |

**Scrambling which amino acid is which costs nothing — it is 0.0002 in the wrong direction.**

## What that means, and it corrects the claim

**The gain is not "learning that this substitution is better than that one in this environment".** If it were, destroying the amino-acid
correspondence would destroy the gain, and it does not.

**What pays is the factored parameterisation itself** — `u = q(t) ⊙ (v_b − v_a)`:

- **multiplicative**: the context gates each response coordinate instead of adding to it;
- **difference-based**: a substitution enters as `v_b − v_a`, so the module is exactly zero when nothing changes;
- **low-rank by construction**: 267k parameters against 656k, in a form the assay's few hundred labels can actually constrain.

**Those are inductive-bias properties, not chemical ones.** The amino-acid table behaves as **20 generic slots**, not as 20 amino acids.

## Why this is worth more than a failed mechanism test

**It tells the method what to claim and what not to.** The honest description is a *structured, capacity-limited representation whose gain comes from its
factorisation*, not a *learned substitution-response chemistry*. **A paper that claimed the latter would be making a claim its own control refutes.**

**And it makes the result easier to place against prior work**: the finding is about the form of the learned term, which is a modelling statement,
rather than about protein-specific chemistry, which would have needed the permuted control to fail.

## What it does not rule out

**The permutation is installed before training and not re-drawn.** A single fixed permutation is enough to break the correspondence, but **it is one
draw**; a different permutation could in principle land differently, and three or four draws would cost almost nothing.

**And it does not say the structure is arbitrary** — a permuted table is still a fixed, shared set of response vectors, **so the result says the
identity is unused, not that the module is unstructured.**

# Retracted: the amino-acid permutation control was vacuous

**The review is right and this control proves nothing. Retracted.**

A fixed random permutation installed before training **is applied consistently to a learnable lookup table**, so after training
`v'_π(a) = v_a` can be learned exactly and the module computes the same function as before. **The permutation is a relabelling of the categories, not
a destruction of the information.** That it costs nothing is therefore not evidence that the identity is unused — **it is evidence that the control
was vacuous**, and the conclusion I drew from it ("the amino-acid identity is worth −0.0002") must be withdrawn.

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

**That number is uninformative and the claim built on it is withdrawn.**

## What a valid control would need

**Either a frozen table** — train the rest of the module with `v` fixed at random initialisation and never updated, so identity cannot be recovered
by relabelling, **or a permutation of the substitution identities within the data** while the table stays learnable, which breaks the correspondence
between an amino acid and the labels rather than renaming it.

**Neither was run.** So the paper says nothing about whether the amino-acid identity is used, and the claim that the gain is "factorisation rather
than chemistry" is **an interpretation the experiment does not support**.

## What the run does still establish, and it is untouched

**The factored term beats an ordinary projection of the same inputs on all four rungs of the block ladder** (+0.003987, +0.004045, +0.004248) and
**+0.003744 with a protein-clustered interval of [+0.001615, +0.005786]**, and **its gain is 3.6× larger within a position than between positions.**
Those do not depend on the permutation control, which is why withdrawing it costs nothing the paper needs.

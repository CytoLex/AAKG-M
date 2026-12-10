# The structured block's gain is concentrated in within-site ordering, which is exactly what it was built for

**The aggregate Spearman this paper reports is carried by knowing which positions are sensitive, not which substitution to make.** Measured by the
parallel analysis: between-site 0.7174 against within-site 0.4904, with the between-site component better in 14 of 14 assays. **So the obvious
question is whether a component built around substitution identity moves the weak number rather than the strong one.**

Decomposed over 289 assay-fold cells, on the three-block base, official-scale runs:

| model | between-site | **within-site** | gap |
|---|---:|---:|---:|
| ordinary projection | 0.8311 | **0.3886** | +0.4425 |
| **environment×substitution** | **0.8352** | **0.4033** | +0.4319 |
| + within-site supervision | **0.8355** | **0.4043** | +0.4312 |

| comparison | between-site | within-site |
|---|---:|---:|
| structured − ordinary | **+0.0041** | **+0.0147** |

**The structured block's advantage is 3.6 times larger on within-site ordering than on between-site ordering.** That is the one thing it was designed
to do — carry `v_b − v_a` so that a substitution's identity matters — and it shows up precisely where the base is weakest.

## Why this is the right closing result

**① It connects the aggregate to the mechanism.** A model that only knew which positions are sensitive would show a between-site gain and nothing
within a site. **The structured block shows the opposite ratio.**

**② It confirms the site decomposition's warning rather than contradicting it.** Within-site is still only **0.40** — barely above chance for
ordering nineteen substitutions — so the structured block **improves the weak component without fixing it.** Both statements are true and the paper
needs both.

**③ And it explains the budget curve.** Within-site ordering needs substitutions seen at the *same* position, so it is the component that should
require more labels and better position coverage — **which is what the budget intervention found: the gain falls from +0.0043 at the full fold to
+0.00005 at 128 labels, and recovers when the same 512 labels are concentrated on 64 positions.**

## The honest boundary

**+0.0147 on within-site is a gain on a number that starts at 0.39.** It moves a weak capability toward less weak, and **it does not make substitution
prediction reliable** — a 0.40 within-site correlation is not what an engineer would act on.

**And this is the same 289-cell, single-fold data as the selection analysis**, so it compares the two arms to each other rather than to the official
three-scheme protocol.

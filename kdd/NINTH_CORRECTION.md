# The exponent is 0.71 — sublinear, not superlinear — and the interaction is not monotone

Two claims in the previous note were wrong. Both were wrong in the direction of making the result look better, which is the direction
worth flagging.

## Claim 1: "the cost is superlinear in the number estimated"

**It is sublinear.** Fitting `cost ∝ K^p` to the four-shard means:

| quartile | K = 2 | K = 4 | K = 16 | exponent p |
|---|---:|---:|---:|---:|
| Q1 smallest | 0.0103 | 0.0219 | 0.0499 | **0.76** |
| Q2 | 0.0063 | 0.0153 | 0.0458 | **0.95** |
| Q3 | 0.0095 | 0.0102 | 0.0254 | **0.47** |
| Q4 largest | 0.0042 | 0.0030 | 0.0127 | **0.53** |
| **pooled** | | | | **0.71** |

**Linear scaling would be p = 1; the measurement is 0.71 and every quartile is at or below 1.** Eight times the weights costs about
five times the score, not eight. **I wrote "superlinear" without doing this arithmetic, and the arithmetic contradicts it.**

**What the sublinearity means**: the cost is not a simple per-parameter penalty. The first weights are the expensive ones and later ones
add less, which is what a **saturating** penalty looks like rather than a growing one — and it is evidence *against* the clean
estimation-noise story, not for it.

## Claim 2: "the spread widens as K rises, which is what capacity predicts"

**The spread does not widen monotonically.** The ratio of the smallest to the largest quartile:

| K | Q1 / Q4 |
|---:|---:|
| 2 | 2.5× |
| 4 | **7.3×** |
| 16 | 3.9× |

**It peaks at K = 4 and comes back down.** A capacity mechanism that interacts multiplicatively would give a ratio that rises with K;
these numbers do not.

**And the exponent being similar across quartiles (0.47 to 0.95, overlapping) is the same fact from the other side**: the dose
scaling does not strongly depend on fold size, so **the two effects are closer to separable than to interacting.**

## What is left, and it is still worth having

| claim | status |
|---|---|
| cost grows with the number of weights estimated | **measured**, dose-response, ten of ten shards |
| **the growth is sublinear, exponent ≈ 0.71** | **measured**, four shards, every quartile at or below 1 |
| cost is larger where the fold is small | **measured**, Spearman −0.37 to −0.50 at K ≥ 4, four shards, p < 0.01 |
| it is not the search over candidates | measured, flat within 0.002 |
| **the two interact multiplicatively** | **not supported** — the ratio is non-monotone and the exponent is flat |

**Four measured claims, one of which is new in this correction** — the exponent — and **one of which has to be withdrawn.**

## What this does to the paper paragraph already drafted

**The paragraph in the section currently says the cost is monotone in labels and grows with the number estimated. Both survive.** It
does not claim superlinearity, so the draft is not wrong — **but it should now also carry the exponent, because 0.71 is a number and
"grows with" is not.**

**And the interaction sentence must not be written.** What goes in its place is the honest shape: **two measured effects, sublinear in
one and inverse in the other, closer to separable than to interacting.**

## The count

**Nine corrections in this line. Six removed confounds, two retracted my own conclusions and restored them, and this one is an
arithmetic claim I asserted without computing.** The pattern that keeps repeating is the same: **a qualitative direction was read off a
table and then described in a word — superlinear, monotone, widening — without the two-line calculation that would have tested the
word.**

**The fix is not more care. It is that every qualitative adjective in this section should carry a number beside it, and the exponent is
where that starts.**

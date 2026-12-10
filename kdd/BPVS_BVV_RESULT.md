# The projection cannot substitute for the per-residue view, and the "substitute" framing was wrong

**The four scores the review asked for already existed; only the comparison was missing.** No new run was needed.

| notation | configuration | score |
|---|---|---:|
| S(B) | `seq + evo` | 0.733810 |
| S(B+P) | `seq + evo` + supervised projection | 0.741215 |
| S(B+V) | `seq + evo` + per-residue view | 0.760690 |
| S(B+V+P) | both | 0.761153 |

| comparison | value |
|---|---:|
| the projection on a base without the view | **+0.007405** |
| **the view on the base without the projection** | **+0.026880** |
| **S(B+P) − S(B+V): can the projection stand in for the view?** | **−0.019475** |
| the projection on a base that has the view | **+0.000463** |

## What this settles

**The projection is worth 3.6 times less than the view it would have to replace.** Adding it to a base that lacks the view reaches 0.741; adding the
view instead reaches 0.761. **So it is not a substitute for anything — it is a small addition, and it is small precisely because it carries a
fraction of what the view carries.**

**And the word "substitute" was wrong in the paper.** I had written that the projection is a partial substitute for the per-residue view on the
grounds that its gain collapsed once the view was present. **That inference does not follow from a collapse**: a small component's contribution
shrinks when a larger component supplies the same information, which is what a *redundant addition* does, and it says nothing about whether it
could replace it. **The direct comparison says it cannot, by a factor of 3.6.**

**The corrected statement**: the per-residue view is worth +0.027 and the projection +0.007 on the same base; together they give +0.0273, so the
projection adds +0.0005 once the view is there. **A small component with a large redundant one beside it.**

## What it changes for the method

**The projection is not a cheaper way to get the per-residue view's information**, which was the only reason it would matter commercially or
scientifically. **It is a small independent signal** whose value is a ten-thousandth of a score point on a strong base.

**And that is worth stating as the finding rather than as a disappointment**: the honest summary of this whole line is that **a representation trained
across proteins recovers about a quarter of what reading the frozen model per-residue provides**, and that fraction is what the collapse measures.

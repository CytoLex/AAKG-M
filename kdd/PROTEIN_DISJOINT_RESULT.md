# The projection survives protein-disjoint splitting

**The control that could have erased the result does not.** 217 assays cover 186 UniProt entries, so an assay-disjoint split can place two
assays of the same protein on opposite sides — a leak the review flagged as the most likely way this effect would turn out to be an artefact.
Re-running with the split keyed on UniProt instead of the assay name:

| comparison | assay-disjoint | **protein-disjoint** | change |
|---|---:|---:|---:|
| supervised projection − base | +0.007609 [+0.00663, +0.00859], 189/212 | **+0.007126 [+0.00617, +0.00809], 187/212** | −0.000483 |
| untrained projection − base | +0.002173 [+0.00163, +0.00271], 160/212 | **+0.002141 [+0.00162, +0.00266], 165/212** | −0.000032 |
| projection on the strong base | +0.000506 [−0.00001, +0.00102], 110/212 | **+0.000224 [−0.00017, +0.00062], 111/212** | −0.000282 |

## What it shows

**The leak was negligible.** Making the split strict costs the supervised projection **0.0005** out of 0.0076 and it still wins on
**187 of 212** assays, with an interval far from zero.

**The supervision share is unchanged**: 71% assay-disjoint, **70% protein-disjoint**. The untrained control moves by 0.00003, which is what
an untrained control should do — it has no protein-specific information to leak.

**And the stacking collapse is firmer, not weaker**: on the strong base the increment is +0.000224 with an interval that now clearly contains
zero, 111 of 212 won. **The projection is a substitute for the per-residue view, confirmed under the stricter split.**

## What this settles

**The one positive method result in this project does not depend on a leak.** That was the strongest remaining objection to it and it is now
measured rather than argued: **the gain is +0.0071 under protein-disjoint evaluation, 187 of 212 assays, with a control that removes the
geometrical part and a stronger base that removes the whole effect.**

## What it does not settle, and it is the honest boundary

**Two things still limit the claim.**

**The base is not the reported method.** These results are measured against a configuration at 0.656, not against the reported 0.663235, which
uses a different block set and configuration averaging. **The claim available here is a paired increment on identical folds, not a new
headline.**

**And the projection is a substitute, not an addition.** On the strong base it is worth +0.0002 with an interval spanning zero. **So the
method result is conditional: a cross-assay trained representation helps a two-block base that lacks the per-residue view, and does not help a
base that has it.**

**That is a real and now well-controlled finding about where information substitutes for information — which is the same shape as everything
else this project measured, and it is measured rather than assumed.**

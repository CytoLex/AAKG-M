### What this contributes to protein engineering

A protein engineer choosing mutations against an assay budget needs a ranking they can act on, and the numbers this paper reports do not
say whether they have one. **The decomposition does.** At a budget of ten candidates the ranking returns a set $1.05$ standard deviations
above a random draw, half of it high-effect against an eighth --- **and the reason it works is that it identifies which positions to avoid,
because within a fixed position the ordering is at chance.**

**That is the deliverable**: a calibrated expectation that the shortlist is worth buying for its choice of positions, and the boundary that
it carries no information about which substitution to make once the position is chosen. **For a practitioner the boundary is worth more than
the mean**, and this one is sharp enough to act on.

Three challenges arise from using AI here. Wet-lab validation is the binding constraint, and this paper places its
claims at the ranking rather than the bench. Assay data is heterogeneous in ways metadata does not capture, so a
category-averaged metric can look stable while individual assays move sharply both ways. And the ecosystem rewards
leaderboard movement over characterisation, which is what a domain user needs most.

We give back to the benchmark we use: verified end to end, per-mutant predictions for all 696,311 variants so the
evaluation stands without our code, and its difficulty structure characterised across categories, sizes and splits.

**What would overturn this** is a cross-assay mechanism the per-assay selection can use, since the adapted projection is the one measured
case and it fails exactly there; or an order of magnitude more labelled variants per assay. **The next experiment is prospective**: assay a shortlist drawn from the ranking and measure whether it becomes a hit rate.

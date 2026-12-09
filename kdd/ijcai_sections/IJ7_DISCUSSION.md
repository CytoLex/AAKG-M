### What this contributes to protein engineering

A protein engineer choosing mutations against an assay budget needs a ranking they can act on, and the field's
papers are not organised around that. Two deliverables follow. The first is a **calibrated expectation**: the top 5% recovers
24.1% of the true top 5%, 7.7x on stability assays against 3.4x on activity, and no advantage on the largest — a profile that lets a laboratory decide how much of the ordering to trust for its own property, which
aggregate Spearman cannot express. The second is **the boundary** — the regressing assays, the category that regresses on average, and the size
regime at parity. For a practitioner the boundary is worth more than the mean: it is the difference between
trusting a ranking on a familiar assay family and being surprised on a new one.

Three challenges arise from using AI here. Wet-lab validation is the binding constraint, and this paper places its
claims at the ranking rather than the bench. Assay data is heterogeneous in ways metadata does not capture, so a
category-averaged metric can look stable while individual assays move sharply both ways. And the ecosystem rewards
leaderboard movement over characterisation, which is what a domain user needs most.

We give back to the benchmark we use: verified end to end, per-mutant predictions for all 696,311 variants so the
evaluation stands without our code, and its difficulty structure characterised across categories, sizes and splits.

### What this work gives, and what would overturn it





The experiment we would run next is prospective: generate a candidate list from the ranking, assay it
alongside a random control, and measure whether the top-of-list lift becomes a hit-rate lift at the bench.
Until then the honest claim is about rankings, not discoveries.

**What would overturn this.** Three developments would move the conclusion, and each is measurable with the protocol of §3.

**A cross-assay mechanism the per-assay selection can actually use.** The adapted projection is the one measured case and it fails
exactly there --- strong readout, no selection. A variant whose signal the inner split resolves would break the claim that
selection cannot exploit cross-assay knowledge at this sample size.

**An order of magnitude more labelled variants per assay.** The block-weight experiment shows the cost of estimating falls as the
fold grows, with rank correlation between label count and cost of $-0.50$ to $-0.57$ across four independent shards. A regime
large enough would make estimable what is not, and move the finding from "estimates do not pay" to "they do not pay *here*".

**A method whose paired improvement is consistent enough to have a narrow interval.** This is deliberately phrased as a property of
the evidence rather than of the effect size: **a predictor that improves most assays by a small but reproducible amount is a real
advance even when each individual difference is far below the assay-to-assay spread**, and an earlier draft wrongly set that spread as
a threshold a new method had to clear.

Each of the three would be reported by the numbers this paper reports.

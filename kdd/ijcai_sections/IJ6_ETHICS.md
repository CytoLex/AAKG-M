### Limitations

**The operating range is specific and \S6 measures it**: top-5\% recall carries a $7.50\times$ lift on stability assays against
$3.36\times$ on activity. The aggregate is the centre of that range, not a property of any one assay.

**The structural experts are inherited, not retrained inside each outer fold**; a fully nested protocol would
retrain them per fold. The headline, the scheme breakdown, the category breakdown and the top-of-list analysis are all computed from the
released per-mutant predictions under the benchmark's own aggregation, so every number in §5 is reproducible from the
file that ships with the paper. An earlier draft reported 0.694 from a separate submitted score file; that file's
unit-level Spearman values differ from the release by 0.008 on average, and the release is what the paper now reports
and what a reader can check.

**Scope of the evaluation.** **Every result in this paper is on ProteinGym's supervised substitution panel**; we report nothing on
indels or on FLIP2's splits, and an earlier draft claimed both. The panel is skewed toward particular families and assay types, and
the top-of-list analysis characterises a *ranking*; turning one into a measured hit rate is a prospective study against a wet-lab
readout. The claims stop at the ranking.

### Ethical considerations

**Dual use.** Protein fitness predictors can be applied to gain-of-function engineering. Our method ranks
a user-supplied set of single-residue variants; it does not generate sequences, does not perform design,
and offers no capability beyond what public ProteinGym baselines already provide. Ranking is nevertheless
the step deciding which candidates a laboratory synthesises. We release predictions for existing public
assays only.





**Data and released artifacts.** All assays are previously published deep-mutational-scanning datasets distributed
by ProteinGym: no new experimental data, no human subjects, no clinical material. The supplementary material adds per-mutant predictions
for the fusion, the out-of-fold predictions of each expert that the allocation analysis needs, the code behind every
reported number, and the recovered kernel. The code is permissively licensed; the expert prediction tables are research-use only because they derive from
third-party methods.


**Reproducibility of the reported figure is bounded, and the bound is stated here rather than discovered later.** The $0.663235$
requires five information blocks, two of which are representations from a second backbone that exists for this work only as a
48~GB cached feature set. \textbf{A standalone implementation that computes its features from the shipped per-residue backbone
reaches $0.654535$} on the same panel, which is $0.0025$ \emph{below} Kermut rather than above it.

**Both numbers are the honest pair.** The predictor described in this paper reaches $0.663235$ and that is what the paper is
about; the artefact a reader can run today reaches $0.654535$, and shipping the two missing blocks would mean shipping a second
backbone. \textbf{We regard the second number as the one a deployment decision should use}, and report the first because it is the
method the paper analyses.

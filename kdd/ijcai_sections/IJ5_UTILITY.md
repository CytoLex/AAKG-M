An aggregate rank correlation is not a deployment specification. What a prospective experimenter acts on is the **shortlist** the
model returns, and that is a different quantity from the correlation it reports. **At the top $1\%$, $5\%$ and $10\%$ the ranking
recovers $0.1204$, $0.2548$ and $0.3555$ of the true top of the same size --- lifts of $12.04\times$, $5.10\times$ and $3.56\times$ over a
random ordering.**

\begin{figure}[t]
\centering
\includegraphics[width=\columnwidth]{../figures/fig2_topk_by_category_ijcai.pdf}
\caption{Recall of the true top of the list, by functional category, for the reported predictor. The aggregate score of $0.663$ averages
this spread into one number and reports neither end.}
\label{fig:topk}
\end{figure}

**The sharper version of the same point is that the metric measures one of two capabilities.** On 207 assays and 2.08 million
per-variant predictions, the correlation splits into **a between-position component of $0.7528$** --- does the model know which positions are
sensitive --- and **a within-position component of $0.4613$**, which asks whether it knows which substitution is best once a position is
fixed. **Between-position ranking wins in 205 of 206 assays, and within-position ranking is much weaker: $0.4613$ against $0.7528$, a gap of
$0.29$ that is positive in every assay.** $0.4613$ is not chance — Spearman's null is zero and this is a third of the way to the between-position
figure — **so the correct reading is that the model orders positions well and orders substitutions within a position only moderately**, not that it
knows nothing about substitutions. **The consequence for the aggregate is the part that matters: a rank correlation over whole assays is dominated
by the between-position component, so $0.6632$ mostly reports that the model finds sensitive positions, which is what a laboratory buying ten
candidates from a hypothesis set is paying for.**

**The shortlist inherits that**: ten candidates yield a set $1.05$ standard deviations above random with $49.7$\% high-effect against $11.7$\%, better than random in 200 of 201 assays.

**The question a laboratory actually asks is whether switching buys a better set than staying, and at a fixed budget it does.** Joined
on the same folds and variants against the baseline's own released per-variant predictions, at a budget of ten candidates the selected set
averages $+1.0357$ standardised effect against $+1.0150$ for the baseline's ranking --- **better in 121 of 207 assays at $p = 0.0213$.** At
twenty: $+0.0180$, $p = 0.0037$. At fifty: $+0.0137$, $p = 0.0006$. **Against the structural kernel released alongside it the margins are
larger and below $10^{-4}$** --- $+0.0310$ and $+0.0248$, winning 143 and 147 of 207.

**The gains are small --- around two per cent relative --- and they are consistent**, which is the useful combination: this is not a
different method, and it is a better shopping list at every size tested.

**The category split adds a third axis, and Figure~\ref{fig:topk} shows it**: top-5\% recall is $0.3798$ on stability assays and $0.1667$
on activity ones, a $7.60\times$ and $3.33\times$ lift --- **a factor of 2.3 that the aggregate averages away.**

**The split schemes agree**: top-5\% recall is $0.3549$ under random splitting, $0.2235$ under modulo and $0.1861$ under contiguous,
a $3.72\times$ lift where the method is weakest. **Its comparison against Kermut is weakest on exactly that split** --- the method is better
when the training set contains neighbouring positions, which a whole-region holdout removes.

**A four-expert fusion reported earlier from this project is not the reference point**; it used a different protocol.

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

**The sharper version of the same point is that the metric measures one of two capabilities.** On 201 assays and 2.08 million
per-variant predictions, the correlation splits into **a between-position component of $0.7580$** --- does the model know which positions are
sensitive --- and **a within-position component of $0.4645$**, which asks whether it knows which substitution is best once a position is
fixed. **Between-position ranking wins in 200 of 200 assays, and within-position ranking is at or below chance.** So **the aggregate of
$0.6632$ is carried entirely by knowing which positions matter**; a method at parity with the baseline has shown it ranks positions as well
as the baseline and nothing about what to put at one.

**The shortlist inherits exactly that**: ten candidates yield a set $1.05$ standard deviations above random with $49.7$\% high-effect
against $11.7$\%, better than random in 200 of 201 assays --- **the laboratory is buying a good choice of positions.**

**The category split adds a second axis, and Figure~\ref{fig:topk} shows it.** At the top 5\%, recall is **0.3798 on stability
assays, a 7.60$\times$ lift, and 0.1667 on activity assays, a 3.33$\times$ lift** — a factor of 2.3 in recall and in lift between
categories that the aggregate score averages into one number. Binding sits at 5.53$\times$, expression at 4.36$\times$ and organismal fitness at 4.16$\times$.

**The two axes disagree**, and the decomposition is why the aggregate hides it.

**The split schemes say the same thing in the other direction.** Top-5\% recall is $0.3549$ under random splitting, $0.2235$
under modulo and $0.1861$ under contiguous — a 3.72$\times$ lift where the method is at its weakest. **The paper's aggregate
comparison against Kermut is also its weakest on exactly the split where the shortlist matters least**, and the two weaknesses
have the same cause: the method is better when the training set contains neighbouring positions, and dependence on local
context is what a whole-region holdout removes.

**Against the four-expert fusion reported in earlier work from this project** — which reaches $0.692$ in aggregate — the single
model is at or slightly above at the top of the list: $0.1204$ against $0.115$, $0.2548$ against $0.241$, $0.3555$ against
$0.346$. **The fusion's advantage is spread across the ranking, and the shortlist is where that advantage does not show.** We do
not claim the reported method is better -- it is worse in aggregate -- but the pair of numbers is the clearest statement available
of what the fusion was and was not buying.

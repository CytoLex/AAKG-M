An aggregate rank correlation is not a deployment specification. What a prospective experimenter acts on is the **shortlist** the
model returns, and that is a different quantity from the correlation it reports. Table~\ref{tab:topk} gives both.

\begin{table}[t]
\centering\small
\begin{tabular}{lrr}
\toprule
top of the list & recall & lift \\
\midrule
top 1\%  & 0.1204 & 12.04$\times$ \\
top 5\%  & 0.2548 & 5.10$\times$ \\
top 10\% & 0.3555 & 3.56$\times$ \\
\bottomrule
\end{tabular}
\caption{Recall of the true top of the list, and the lift over a random ranking, for the reported predictor on 217 assays.}
\label{tab:topk}
\end{table}

\begin{figure}[t]
\centering
\includegraphics[width=\columnwidth]{../figures/fig2_topk_by_category_ijcai.pdf}
\caption{Recall of the true top of the list, by functional category, for the reported predictor. The aggregate score of $0.663$ averages
this spread into one number and reports neither end.}
\label{fig:topk}
\end{figure}

**The category split is the point, and Figure~\ref{fig:topk} is that point.** At the top 5\%, recall is **0.3798 on stability
assays, a 7.60$\times$ lift, and 0.1667 on activity assays, a 3.33$\times$ lift** — a factor of 2.3 in recall and in lift between
categories that the aggregate score averages into one number. Binding sits at 5.53$\times$, expression at 4.36$\times$ and organismal fitness at 4.16$\times$.

**So the same predictor that carries a $7.60\times$ lift on a stability assay carries $3.33\times$ on an activity one**, and the
aggregate score of $0.663$ reports neither. **$3.33\times$ over a random ordering is well above chance** --- a random ranking
recovers $5\%$ of the true top $5\%$ and this one recovers $16.7\%$ --- so the finding is that activity is the weakest category by a
factor of 2.3, not that it is unusable. A group deciding whether to run the shortlist against a candidate set should
read the category line, not the headline.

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

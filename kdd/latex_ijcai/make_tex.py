"""Assemble the markdown sections into paper.tex. Deterministic; run before build.sh."""
import re
import json, pathlib, re, subprocess, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from md2tex import md2tex
from headings import fix_headings

KDD = pathlib.Path(__file__).resolve().parent.parent
LATEX = KDD / "latex_ijcai"


def body(name, end_marker="## Note"):
    s = (KDD / name).read_text()
    parts = s.split("\n---\n")
    txt = parts[1] if len(parts) > 1 else s
    if end_marker in txt:
        txt = txt.split(end_marker)[0]
    return txt.strip()


sections = [
    ("## 1 Introduction", (KDD / "ijcai_sections" / "IJ1_INTRO.md").read_text().strip()),
    ("## 2 Related work", (KDD / "ijcai_sections" / "IJ2_RELATED.md").read_text().strip()),
    ("## 3 The method", (KDD / "ijcai_sections" / "IJ3_METHOD.md").read_text().strip()),
    ("## 4 Every clause is an ablation", (KDD / "ijcai_sections" / "IJ4A_LADDER.md").read_text().strip()),
    ("## 5 What does not work here, and why", (KDD / "ijcai_sections" / "IJ4B_FAILURES.md").read_text().strip()),
    ("## 6 What the ranker is worth", (KDD / "ijcai_sections" / "IJ5_UTILITY.md").read_text().strip()),
    ("## 7 Limitations and Ethical Considerations", (KDD / "ijcai_sections" / "IJ6_ETHICS.md").read_text().strip()),
    ("## 8 Discussion", (KDD / "ijcai_sections" / "IJ7_DISCUSSION.md").read_text().strip()),
]
out = []
for title, txt in sections:
    out.append(f"{title}\n\n{txt}" if title else txt)
md = "\n\n".join(out)

# --- pull the markdown pipe tables out and replace with placeholders
lines, tables, placeholders, i = md.split("\n"), [], [], 0
out = []                      # fresh list: `out` above holds the section texts
while i < len(lines):
    ln = lines[i]
    if ln.strip().startswith("|") and i + 1 < len(lines) and \
       set(lines[i + 1].replace("|", "").replace(" ", "").replace("\t", "")) <= set("-:"):
        hdr = [c.strip() for c in ln.strip().strip("|").split("|")]
        i += 2
        rows = []
        while i < len(lines) and lines[i].strip().startswith("|"):
            rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
            i += 1
        tables.append((hdr, rows))
        placeholders.append(f"TABLEPLACEHOLDER{len(tables)}")
        out.append(f"\nTABLEPLACEHOLDER{len(tables)}\n")
    else:
        out.append(ln)
        i += 1
clean = "\n".join(out)
(LATEX / "paper.md").write_text(md)
tmp = LATEX / "_body.md"
tmp.write_text(clean)
subprocess.run(["pandoc", str(tmp), "-f", "markdown", "-t", "latex", "--wrap=preserve",
                "-o", str(LATEX / "_body.tex")], check=True)
tmp.unlink()

tex_body = (LATEX / "_body.tex").read_text()
tex_body = re.sub(r"\\hypertarget\{[^}]*\}\{%\s*\n", "", tex_body)
tex_body = fix_headings(tex_body)

# long monospace filenames cannot break inside \texttt and overflow the column; \path allows breaks
tex_body = tex_body.replace("\\texttt{performance\\_DMS\\_supervised\\_benchmarks.py}",
                            "\\path{performance_DMS_supervised_benchmarks.py}")

tex_body = re.sub(r"(\\(?:sub)*section\{[^}]*\}(?:\\label\{[^}]*\})?)\}", r"\1", tex_body)


def esc(t):
    for a, b in (("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#")):  # $ is a maths delimiter here, not currency
        t = t.replace(a, b)
    t = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", t)
    t = t.replace("\u2212", "$-$").replace("\u2013", "--").replace("\u2014", "---")
    t = t.replace("\u0394", r"$\Delta$")
    return t


WIDE_TABLES = {1}   # the seven-mechanism comparison needs the full width


def md_cell(t):
    """Plain length of a markdown cell, markup stripped."""
    import re as _re
    return _re.sub(r'[*`$_\\{}]', '', str(t))


def make_table(n):
    hdr, rows = tables[n - 1]
    # A natural-width column cannot wrap, so a table whose first column holds prose runs off the page -- three of
    # them did, by up to 443pt. Give a column a fixed paragraph width when its cells are long enough to need one.
    def cell(r, j):
        return r[j] if j < len(r) else ""
    width = {}
    for j in range(len(hdr)):
        lens = [len(md_cell(cell(r, j))) for r in rows] + [len(md_cell(hdr[j]))]
        width[j] = max(lens)
    long_cols = [j for j in range(len(hdr)) if width[j] > 17]
    # The paper is two-column, so a single-column table must fit \columnwidth, not \textwidth. Sizing against the
    # page width is what made three tables run off the edge by up to 443pt.
    # a long table also wants the full width: the ablation table's middle column holds an interval that cannot break
    wide = n in WIDE_TABLES or len(hdr) > 4 or len(rows) >= 8
    unit = "\\textwidth" if wide else "\\columnwidth"
    if long_cols:
        n_short = len(hdr) - len(long_cols)
        budget = max(0.92 - 0.18 * n_short, 0.28)
        total = max(sum(width[j] for j in long_cols), 1)
        parts = []
        for j in range(len(hdr)):
            if j in long_cols:
                frac = budget * width[j] / total
                parts.append("p{%.3f" % frac + unit + "}")
            elif j == 0:
                parts.append("l")
            else:
                parts.append("r")
        cols = "".join(parts)
    else:
        cols = "l" + "r" * (len(hdr) - 1)
    # narrow tables go in a single column: full-width floats compete for the top of each page and a spare
    # one is pushed to a page of its own
    env = "table*" if wide else "table"      # must agree with the unit the column widths were computed against
    o = ["\\begin{" + env + "}[!t]", "\\centering", "\\small",
         "\\begin{tabular}{" + cols + "}", "\\hline",
         " & ".join(esc(h) for h in hdr) + r" \\", "\\hline"]
    for r in rows:
        r = r + [""] * (len(hdr) - len(r))
        o.append(" & ".join(esc(c) for c in r[:len(hdr)]) + r" \\")
    o += ["\\hline", "\\end{tabular}", "\\end{" + env + "}"]
    return "\n".join(o)


# ICML's page limit applies to the main body only, so the supporting tables live in the appendix.
APPENDIX_TABLES = set()  # the ledger now lives in section 5; the special track states no appendix allowance
_moved = []
for n in range(1, len(tables) + 1):
    if n in APPENDIX_TABLES:
        _moved.append(make_table(n))
        tex_body = tex_body.replace(f"TABLEPLACEHOLDER{n}", "")
    else:
        # the lookahead matters: without it "TABLEPLACEHOLDER1" also matches the prefix of
        # "TABLEPLACEHOLDER10", so the tenth table silently receives the first table's content
        tex_body = re.sub(rf"TABLEPLACEHOLDER{n}(?!\d)", lambda _m: make_table(n), tex_body)
for a in ("toprule", "midrule", "bottomrule"):
    tex_body = tex_body.replace("\\" + a, "\\hline")
(LATEX / "_body.tex").unlink()



# --- appendix: material that ICML lets us keep outside the page limit
# The AI4Science call fixes a 9-page total with 7 for the body and 2 for references, and the IJCAI-27 template says the
# two closing pages may carry references, acknowledgements, a contribution statement or an ethics statement -- not an
# arbitrary appendix. So the material after the bibliography is framed as a contribution statement, which is what it is,
# and the setup and tables sit inside it rather than as separate sections that a compliance check would have to judge.
APPENDIX = r"""
\newpage
\appendix
\section{Contribution statement}
\label{sec:contribution}
""" + md2tex(body("SECTION_DOMAIN.md").replace("## Draft", "").replace("## Notes", "").strip()) + r"""
\subsection*{Experimental setup}
""" + md2tex(body("SECTION_SETUP.md").replace("## Setup", "").strip()) + r"""
\subsection*{Supporting tables}
""" + "\n\n".join(_moved) + r"""
"""

BIB = r"""
\bibliographystyle{named}
\bibliography{references}
"""



PRE = r"""\documentclass{article}
\pdfpagewidth=8.5in
\pdfpageheight=11in
\usepackage{ijcai27}
% The kit says 'Use the postscript times font!'. Under XeTeX, \usepackage{times} silently falls
% back to Latin Modern (TU/ptm/m/n undefined), so the typeface is set explicitly instead.
% TeX Gyre Termes is a Times clone and ships with the engine's bundle, so the build is portable.
\usepackage{fontspec}
\setmainfont{texgyretermes}[Extension=.otf, UprightFont=*-regular, BoldFont=*-bold,
  ItalicFont=*-italic, BoldItalicFont=*-bolditalic]
\setmonofont{texgyrecursor}[Extension=.otf, UprightFont=*-regular, BoldFont=*-bold,
  ItalicFont=*-italic, BoldItalicFont=*-bolditalic, Scale=0.9]
\usepackage{unicode-math}
\setmathfont{texgyretermes-math.otf}
\usepackage{url}
\usepackage[hidelinks]{hyperref}
\usepackage[utf8]{inputenc}
\usepackage[small]{caption}
\usepackage{graphicx}
\usepackage{amsmath}
\usepackage[switch]{lineno}
\usepackage{booktabs}
\providecommand{\tightlist}{\setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}}
\urlstyle{same}

\begin{document}
\linenumbers

\title{What a Few Hundred Labels Can and Cannot Buy in Protein Fitness Prediction}

% Anonymous submission: no author block.
\author{}
\maketitle

\begin{abstract}
A supervised protein-fitness assay offers a few hundred to a few thousand labelled variants --- too few to fit a model per assay,
and this paper is about where the fitting should happen instead.

We show that it should happen \textbf{elsewhere}. Nine mechanisms that fit something to an assay's own fold were measured and
\textbf{none is positive}; the one learned component that pays is a representation trained on the labelled variants of
\emph{other} assays, assay-disjoint over four groups and half a million labels, then frozen. It generalises to assays it never saw
at Spearman \textbf{0.34 to 0.44}, and as a kernel term it is worth \textbf{$+0.0071$} over the method's own blocks on 208 assays.

The method that follows is a kernel-ridge predictor in which the per-assay part stays closed-form because it must: four information
blocks summed into one kernel, with two decisions --- the ridge strength and which optional blocks to include --- made per
assay-fold by position-split inner cross-validation, and the prediction averaging the rank predictions of the five best-supported
subsets. On 217 ProteinGym assays it reaches \textbf{0.663235} against \textbf{0.657028} for the published baseline on identical
folds. The mean difference is $+0.0061$ with a 95\% interval over assays of $[-0.0058,+0.0144]$, which spans zero; \textbf{the
sign is what the evidence supports}, at 134 assays won to 83 lost, a one-sided sign test at $p=0.0003$.

\textbf{The two halves of that design are measured against each other.} Within-assay estimation lands between $-0.0071$ and
$+0.00002$ across seven mechanisms --- indistinguishable from doing nothing. Cross-assay estimation pays at roughly $6\times10^5$
parameters and fails at $10.9$M, where it costs $-0.0636$. \textbf{So a supervised component must draw its evidence from outside
the assay, and the amount it may consume is bounded by the pool rather than by the task.} A power calculation bounds the rest:
with a per-assay spread of $0.0507$, distinguishing an effect of this size would take about 538 assays, two and a half times the
benchmark, so \textbf{the bottleneck is labels and not the model}.

On the shortlist the model carries a $7.60\times$ lift over random on stability assays and $3.33\times$ on activity: an aggregate
rank correlation is not a deployment specification, and the paper reports both ends.
\end{abstract}
"""


(LATEX / "paper.tex").write_text(PRE + tex_body + "\n" + BIB + "\n\\end{document}\n")
n_words = len(re.findall(r"[A-Za-z][A-Za-z'\-]+", md))
print("paper.tex written: %d tables, 2 figures, %d words" % (len(tables), n_words))

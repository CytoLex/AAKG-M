"""The official metric, in one file, from a table of per-assay predictions.

The benchmark's aggregation is not the mean of the per-assay correlations, and most of the disagreements between reported numbers in this
project came from mixing the two. This file is the single implementation: give it per-assay Spearman values keyed by assay and scheme and it
returns the official figure, and it also returns the plain mean so the difference is visible rather than implicit.

    per assay, per scheme:  Spearman(prediction, truth)
    over the schemes:       arithmetic mean
    within (UniProt, category): mean
    over the five categories:   mean

Usage: python3 aggregate.py <per_assay_scheme.csv> [ref.csv]
       the csv needs columns: assay, scheme, spearman
"""
import sys

import numpy as np
import pandas as pd


def official(df, ref):
    """df: assay, scheme, spearman | ref: indexed by assay with UniProt_ID and coarse_selection_type."""
    per_assay = df.groupby("assay")["spearman"].mean().to_frame("v")
    per_assay = per_assay.join(ref[["UniProt_ID", "coarse_selection_type"]], how="inner").dropna()
    if per_assay.empty:
        return float("nan"), float("nan"), 0
    within = per_assay.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean()
    over_cat = within.groupby(level=1).mean()
    return float(over_cat.mean()), float(per_assay["v"].mean()), int(per_assay.shape[0])


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "per_assay_scheme.csv"
    refp = sys.argv[2] if len(sys.argv) > 2 else "ref_slim.csv"
    df = pd.read_csv(path)
    ref = pd.read_csv(refp).set_index("DMS_id")
    off, plain, n = official(df, ref)
    print(f"assays        {n}")
    print(f"official      {off:.6f}")
    print(f"plain mean    {plain:.6f}")
    print(f"difference    {off - plain:+.6f}   <- the two are not the same number and neither is the other")


if __name__ == "__main__":
    main()

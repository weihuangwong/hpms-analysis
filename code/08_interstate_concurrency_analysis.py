#!/usr/bin/env python3
"""
Interstate Concurrency / Overlap Analysis (QA/QC)

For each state, identifies RouteIDs that have any section with F_SYSTEM = 1 (Interstate).
For those routes, calculates the overlap/concurrency ratio:
  - Merge all sections by their [BEGIN_POINT, END_POINT] intervals
  - ratio = sum(merged lengths) / sum(individual lengths)
  - ratio = 1.0 means no overlap; ratio < 1.0 means overlap/concurrency exists

Then averages the ratio across all eligible routes per state.

Output: output/interstate_concurrency.csv
"""

import pandas as pd
import numpy as np
import sys

PARQUET_PATH = "output/hpms_national.parquet"
OUTPUT_PATH = "output/interstate_concurrency.csv"
OUTPUT_ROUTE_PATH = "output/interstate_concurrency_by_route.csv"


def merge_intervals(begins, ends):
    """
    Merge overlapping intervals and return total merged length.

    Parameters
    ----------
    begins, ends : array-like of floats

    Returns
    -------
    float : total length of merged intervals
    """
    intervals = sorted(zip(begins, ends))
    merged_length = 0.0
    cur_start, cur_end = None, None

    for start, end in intervals:
        # Skip invalid sections
        if end <= start:
            continue
        if cur_start is None:
            cur_start, cur_end = start, end
        elif start <= cur_end:
            # Overlapping or touching: extend
            cur_end = max(cur_end, end)
        else:
            # Gap: close previous interval, start new
            merged_length += cur_end - cur_start
            cur_start, cur_end = start, end

    if cur_start is not None:
        merged_length += cur_end - cur_start

    return merged_length


def compute_concurrency_ratio(grp):
    """
    Given a DataFrame group of sections for one route, compute:
      ratio = merged_length / sum_of_lengths
    Returns NaN if sum_of_lengths == 0.
    """
    begins = grp["BEGIN_POINT"].values
    ends = grp["END_POINT"].values

    # Sum of individual section lengths
    lengths = ends - begins
    valid = lengths > 0
    sum_lengths = lengths[valid].sum()

    if sum_lengths <= 0:
        return np.nan

    merged = merge_intervals(begins[valid], ends[valid])
    return merged / sum_lengths


def main():
    print("Loading parquet...", flush=True)
    df = pd.read_parquet(
        PARQUET_PATH,
        columns=["STATE_ID", "ROUTE_ID", "BEGIN_POINT", "END_POINT", "F_SYSTEM"],
    )
    print(f"  Loaded {len(df):,} rows", flush=True)

    # Keep rows with valid BEGIN/END points
    df = df.dropna(subset=["BEGIN_POINT", "END_POINT", "ROUTE_ID"])
    df = df[df["END_POINT"] > df["BEGIN_POINT"]]

    # Identify routes that have at least one section with F_SYSTEM == 1
    interstate_mask = df["F_SYSTEM"] == 1.0
    interstate_routes = (
        df[interstate_mask]
        .groupby("STATE_ID")["ROUTE_ID"]
        .unique()
        .reset_index()
        .rename(columns={"ROUTE_ID": "eligible_routes"})
    )

    # Build a set of (STATE_ID, ROUTE_ID) pairs that are eligible
    eligible_set = set()
    for _, row in interstate_routes.iterrows():
        for rid in row["eligible_routes"]:
            eligible_set.add((row["STATE_ID"], rid))

    print(f"  Eligible (state, route) pairs: {len(eligible_set):,}", flush=True)

    # Filter df to eligible routes only
    df["_key"] = list(zip(df["STATE_ID"], df["ROUTE_ID"]))
    df_eligible = df[df["_key"].isin(eligible_set)].copy()
    df_eligible.drop(columns=["_key"], inplace=True)

    print(f"  Rows for eligible routes: {len(df_eligible):,}", flush=True)
    print("Computing per-route concurrency ratios...", flush=True)

    # Compute ratio per (STATE_ID, ROUTE_ID)
    route_results = (
        df_eligible.groupby(["STATE_ID", "ROUTE_ID"])
        .apply(compute_concurrency_ratio, include_groups=False)
        .reset_index()
        .rename(columns={0: "concurrency_ratio"})
    )

    # Add section count and total individual length for reference
    route_stats = (
        df_eligible.groupby(["STATE_ID", "ROUTE_ID"])
        .agg(
            n_sections=("BEGIN_POINT", "count"),
            sum_section_length=("END_POINT", lambda x: (x - df_eligible.loc[x.index, "BEGIN_POINT"]).sum()),
        )
        .reset_index()
    )

    route_results = route_results.merge(route_stats, on=["STATE_ID", "ROUTE_ID"])
    route_results = route_results.dropna(subset=["concurrency_ratio"])
    route_results = route_results.sort_values(["STATE_ID", "ROUTE_ID"])

    # Per-state summary: average concurrency ratio across eligible routes
    state_summary = (
        route_results.groupby("STATE_ID")
        .agg(
            n_routes=("ROUTE_ID", "count"),
            mean_concurrency_ratio=("concurrency_ratio", "mean"),
            min_concurrency_ratio=("concurrency_ratio", "min"),
            max_concurrency_ratio=("concurrency_ratio", "max"),
        )
        .reset_index()
    )

    # Map STATE_ID to state abbreviation using known mapping
    STATE_MAP = {
        1: "AL", 2: "AK", 4: "AZ", 5: "AR", 6: "CA", 8: "CO", 9: "CT",
        10: "DE", 11: "DC", 12: "FL", 13: "GA", 15: "HI", 16: "ID",
        17: "IL", 18: "IN", 19: "IA", 20: "KS", 21: "KY", 22: "LA",
        23: "ME", 24: "MD", 25: "MA", 26: "MI", 27: "MN", 28: "MS",
        29: "MO", 30: "MT", 31: "NE", 32: "NV", 33: "NH", 34: "NJ",
        35: "NM", 36: "NY", 37: "NC", 38: "ND", 39: "OH", 40: "OK",
        41: "OR", 42: "PA", 44: "RI", 45: "SC", 46: "SD", 47: "TN",
        48: "TX", 49: "UT", 50: "VT", 51: "VA", 53: "WA", 54: "WV",
        55: "WI", 56: "WY", 72: "PR",
    }
    state_summary["state"] = state_summary["STATE_ID"].map(STATE_MAP)
    route_results["state"] = route_results["STATE_ID"].map(STATE_MAP)

    # Sort by mean concurrency ratio (ascending = most overlap first)
    state_summary = state_summary.sort_values("mean_concurrency_ratio")

    # Save outputs
    state_summary.to_csv(OUTPUT_PATH, index=False)
    route_results.to_csv(OUTPUT_ROUTE_PATH, index=False)

    print(f"\nState-level summary saved to: {OUTPUT_PATH}")
    print(f"Route-level detail saved to:  {OUTPUT_ROUTE_PATH}")

    # Print state summary table
    print("\n" + "=" * 80)
    print("INTERSTATE CONCURRENCY ANALYSIS — STATE SUMMARY")
    print("(ratio < 1.0 indicates overlap/concurrency; lower = more overlap)")
    print("=" * 80)
    print(f"{'State':<6} {'N Routes':>9} {'Mean Ratio':>12} {'Min Ratio':>11} {'Max Ratio':>11}")
    print("-" * 55)
    for _, row in state_summary.iterrows():
        print(
            f"{row['state']:<6} {row['n_routes']:>9,} {row['mean_concurrency_ratio']:>12.4f} "
            f"{row['min_concurrency_ratio']:>11.4f} {row['max_concurrency_ratio']:>11.4f}"
        )

    print("\nRoutes with most overlap (ratio < 0.80):")
    low = route_results[route_results["concurrency_ratio"] < 0.80].sort_values("concurrency_ratio")
    if len(low) == 0:
        print("  None found.")
    else:
        print(low[["state", "ROUTE_ID", "n_sections", "sum_section_length", "concurrency_ratio"]].head(20).to_string(index=False))


if __name__ == "__main__":
    main()

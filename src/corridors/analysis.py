"""The calculations behind the hypotheses, as pure functions on pandas DataFrames.

Each takes tidy tables in the shapes the DuckDB views return and gives back a small table ready to
plot or print. Nothing here reads files, so every function is unit-tested on hand-made frames.
"""

from __future__ import annotations

import pandas as pd

VALUE = "refugees_and_asylum_seekers"


def share_hosted_in(
    arcs: pd.DataFrame, origins: list[str], hosts: list[str], value: str = VALUE
) -> pd.DataFrame:
    """H1. For people from `origins`, the share living in `hosts` by year: year, in_hosts, total, share."""
    a = arcs[arcs["coo_iso"].isin(origins)]
    total = a.groupby("year")[value].sum()
    in_hosts = a[a["coa_iso"].isin(hosts)].groupby("year")[value].sum()
    out = pd.DataFrame({"total": total, "in_hosts": in_hosts}).fillna(0).reset_index()
    out["in_hosts"] = out["in_hosts"].astype("int64")
    out["share"] = out["in_hosts"] / out["total"].where(out["total"] > 0)
    return out


def corridor_series(arcs: pd.DataFrame, origin: str, hosts: list[str], value: str = VALUE) -> pd.DataFrame:
    """H2. One column per host: people from `origin` living in each of `hosts`, by year."""
    a = arcs[(arcs["coo_iso"] == origin) & (arcs["coa_iso"].isin(hosts))]
    wide = a.pivot_table(index="year", columns="coa_iso", values=value, aggfunc="sum", fill_value=0)
    return wide.reindex(columns=hosts, fill_value=0).reset_index()


def year_on_year_change(arcs: pd.DataFrame, value: str = VALUE) -> pd.DataFrame:
    """H3. The change in every origin-host stock from the previous year's stock.

    A pair absent in one year is read as 0 in that year, so every row has a change from 2011 on.
    Change is net: arrivals minus returns, resettlement, naturalisation, deaths and verification
    exercises, so it is labelled "change in stock", never arrivals.
    """
    years = range(arcs["year"].min(), arcs["year"].max() + 1)
    wide = arcs.pivot_table(
        index=["coo_iso", "coa_iso"], columns="year", values=value, aggfunc="sum", fill_value=0
    )
    wide = wide.reindex(columns=list(years), fill_value=0)
    long = wide.stack().rename("stock").reset_index()
    long = long.rename(columns={"level_2": "year"}) if "level_2" in long.columns else long
    long = long.sort_values(["coo_iso", "coa_iso", "year"])
    long["previous"] = long.groupby(["coo_iso", "coa_iso"])["stock"].shift(1)
    long["change"] = long["stock"] - long["previous"]
    return long.dropna(subset=["previous"]).reset_index(drop=True)


def rank_changes(changes: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """The n largest year-on-year increases across every origin-host pair, largest first."""
    return changes.sort_values("change", ascending=False).head(n).reset_index(drop=True)


def idps_per_refugee(internal: pd.DataFrame) -> pd.DataFrame:
    """H4. Conflict IDP stock divided by people abroad, by origin and year. Empty where either is missing."""
    out = internal[["iso3", "crisis", "year", "abroad", "idps_conflict_stock"]].copy()
    ok = (out["abroad"] > 0) & out["idps_conflict_stock"].notna()
    out["idps_per_refugee"] = (out["idps_conflict_stock"] / out["abroad"]).where(ok)
    return out


def conflict_vs_disaster(internal: pd.DataFrame) -> pd.DataFrame:
    """H6. Share of new internal displacements in a year that IDMC attributes to disasters, with the
    change in the stock abroad in the same year, by origin and year."""
    out = internal.sort_values(["iso3", "year"]).copy()
    out["idps_new_total"] = out["idps_conflict_new"].fillna(0) + out["idps_disaster_new"].fillna(0)
    out["disaster_share_of_new"] = (out["idps_disaster_new"].fillna(0) / out["idps_new_total"]).where(
        out["idps_new_total"] > 0
    )
    out["abroad_change"] = out.groupby("iso3")["abroad"].diff()
    return out


def top_hosts(
    load: pd.DataFrame, year: int, column: str = "per_1000_all_origins", n: int = 10
) -> pd.DataFrame:
    """Hosting load: the n hosts with the highest value of `column` in `year`."""
    y = load[(load["year"] == year) & load[column].notna()]
    return y.sort_values(column, ascending=False).head(n).reset_index(drop=True)


def spearman(x: pd.Series, y: pd.Series) -> float:
    """Spearman rank correlation of two series, on the rows where both are present."""
    df = pd.DataFrame({"x": x, "y": y}).dropna()
    if len(df) < 3:
        return float("nan")
    return float(df["x"].rank().corr(df["y"].rank()))

"""Compare the loaded totals with the same figures as published through a second channel.

1. UNHCR: the API extract against the per-country CSVs UNHCR publishes on HDX ("residing in <country>"),
   for every origin-asylum-year row and for every asylum-country-year total.
2. IDMC: the GIDD conflict stock from HDX against IDMC's figures as republished by UNHCR (API `idmc`
   endpoint), for every country-year of the seven origins, and for every country-year at all.

`compare` is pure and unit-tested; `run` reads the files and writes docs/checks.md.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from corridors.countries import ORIGINS
from corridors.download import RAW, ROOT
from corridors.load import (
    FILES,
    idmc_disasters_by_year,
    read_idmc_conflict,
    read_idmc_disasters,
    read_unhcr_idmc,
    read_unhcr_population,
    read_unhcr_solutions,
)

CHECKS_MD = ROOT / "docs" / "checks.md"
HDX_HOSTS = ["TCD", "NER", "CMR", "MRT", "EGY", "SSD", "BFA", "MLI", "NGA", "SDN", "CIV", "TGO"]
HDX_RENAME = {
    "Year": "year",
    "Country of Origin Code": "coo_iso",
    "Country of Asylum Code": "coa_iso",
    "Refugees": "refugees",
    "Asylum seekers": "asylum_seekers",
}
# The HDX CSVs spell two non-country origins differently from the API: "unknown" and "stateless".
HDX_CODE_FIX = {"UKN": "UNK", "STA": "XXA"}


@dataclass
class Comparison:
    name: str
    keys: list[str]
    compared: int
    mismatches: pd.DataFrame
    only_left: int = 0
    only_right: int = 0
    notes: list[str] = field(default_factory=list)

    @property
    def matched(self) -> int:
        """Rows present on both sides with equal values."""
        both = int((self.mismatches["_merge"] == "both").sum()) if len(self.mismatches) else 0
        return self.compared - both


def compare(
    left: pd.DataFrame, right: pd.DataFrame, keys: list[str], values: list[str], name: str = ""
) -> Comparison:
    """Rows present in both tables (by `keys`) whose `values` differ, plus how many rows each side has alone.

    Rows missing on one side are not mismatches by themselves (UNHCR drops rows with every value 0 in
    some products), unless the other side has a non-zero value: those are listed as mismatches too.
    """
    merged = left.merge(right, on=keys, how="outer", suffixes=("_left", "_right"), indicator=True)
    both = merged[merged["_merge"] == "both"]
    diff = pd.Series(False, index=both.index)
    for v in values:
        diff |= both[f"{v}_left"].fillna(0).astype("int64") != both[f"{v}_right"].fillna(0).astype("int64")
    mism = both[diff].copy()
    only_left = merged[merged["_merge"] == "left_only"]
    only_right = merged[merged["_merge"] == "right_only"]
    nonzero_left = only_left[(only_left[[f"{v}_left" for v in values]].fillna(0) != 0).any(axis=1)]
    nonzero_right = only_right[(only_right[[f"{v}_right" for v in values]].fillna(0) != 0).any(axis=1)]
    mism = pd.concat([mism, nonzero_left, nonzero_right])
    cols = keys + [f"{v}_{side}" for v in values for side in ("left", "right")] + ["_merge"]
    mism = mism[cols].sort_values(keys).reset_index(drop=True)
    return Comparison(name, keys, len(both), mism, len(only_left), len(only_right))


def round_like(value: float, headline: float) -> int:
    """`value` rounded to the precision the headline was printed at.

    A headline such as 354,000 has three significant digits, 9,100,000 has two and 210 has two, so the
    comparison asks whether the full figure rounds to the headline, not whether it equals it.
    """
    if headline == 0:
        return int(round(value))
    digits = str(int(headline)).rstrip("0")
    sig = len(digits)
    magnitude = 10 ** (len(str(int(headline))) - sig)
    return int(round(value / magnitude) * magnitude)


def read_headlines(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


def grid_check(
    raw: Path = RAW, headlines: Path = ROOT / "data" / "grid2026_headline_figures.csv"
) -> Comparison:
    """IDMC's HDX files against the headline figures printed in the GRID 2026 report, at the report's
    own precision. The report figures were transcribed by hand into data/grid2026_headline_figures.csv
    (each with its page and quote); the PDF itself is pinned in the manifest."""
    conflict = read_idmc_conflict(raw / FILES["idmc_conflict"])
    disasters = idmc_disasters_by_year(read_idmc_disasters(raw / FILES["idmc_disasters"]))
    head = read_headlines(headlines)
    rows = []
    for r in head.itertuples(index=False):
        if r.measure == "conflict_new":
            v = conflict.loc[(conflict.iso3 == r.iso3) & (conflict.year == r.year), "new_displacement"]
        elif r.measure == "conflict_stock":
            v = conflict.loc[(conflict.iso3 == r.iso3) & (conflict.year == r.year), "total_displacement"]
        elif r.measure == "disaster_new":
            v = disasters.loc[(disasters.iso3 == r.iso3) & (disasters.year == r.year), "new_displacement"]
        else:
            raise ValueError(r.measure)
        value = float(v.iloc[0]) if len(v) else float("nan")
        rows.append(
            {
                "iso3": r.iso3,
                "year": r.year,
                "measure": r.measure,
                "hdx_value": value,
                "hdx_rounded": round_like(value, r.headline) if value == value else None,
                "grid_headline": r.headline,
                "page": r.page,
            }
        )
    df = pd.DataFrame(rows)
    df["hdx_value"] = df["hdx_value"].round().astype("Int64")
    mism = df[df["hdx_rounded"] != df["grid_headline"]].reset_index(drop=True)
    mism["_merge"] = "both"
    c = Comparison(
        "IDMC HDX files against GRID 2026 headline figures", ["iso3", "year", "measure"], len(df), mism
    )
    c.notes.append("Compared at the precision of each printed headline (see `round_like`).")
    return c, df


SITUATION_HOSTS = ["EGY", "ETH", "LBY", "SSD", "TCD", "UGA", "CAF"]  # UNHCR's Sudan situation countries


def unhcr_printed_check(
    raw: Path = RAW, headlines: Path = ROOT / "data" / "unhcr_printed_figures.csv"
) -> Comparison:
    """The UNHCR API extract against figures UNHCR printed in Global Trends 2025 and the Global Report
    2025 Sudan situation overview, at the printed precision. unhcr.org refuses scripts, so the figures
    were read by Jack's chat and transcribed into data/unhcr_printed_figures.csv with their URLs and
    quotes (decision B15). The situation set is UNHCR's seven neighbouring host countries."""
    pop = read_unhcr_population(raw / FILES["unhcr_population"])
    sol = read_unhcr_solutions(raw / FILES["unhcr_solutions"])
    sdn = pop[(pop.coo_iso == "SDN") & ~pop.coa_iso.isin(["UNK", "XXA"])]
    world = sdn.groupby("year")["refugees"].sum()
    situation = sdn[sdn.coa_iso.isin(SITUATION_HOSTS)].groupby("year")[["refugees", "asylum_seekers"]].sum()
    returns = sol[sol.coo_iso == "SDN"].groupby("year")["returned_refugees"].sum()
    head = read_headlines(headlines)
    rows = []
    for r in head.itertuples(index=False):
        y = int(r.year)
        if r.measure == "sudanese_refugees_world":
            value = float(world.get(y, float("nan")))
        elif r.measure == "sudanese_refugees_world_change_pct":
            value = 100 * (world.get(y, float("nan")) / world.get(y - 1, float("nan")) - 1)
        elif r.measure == "sudan_idps_idmc":
            conflict = read_idmc_conflict(raw / FILES["idmc_conflict"])
            v = conflict.loc[(conflict.iso3 == "SDN") & (conflict.year == y), "total_displacement"]
            value = float(v.iloc[0]) if len(v) else float("nan")
        elif r.measure == "sudan_situation_refugees":
            value = float(situation.loc[y, "refugees"]) if y in situation.index else float("nan")
        elif r.measure == "sudan_situation_asylum_seekers":
            value = float(situation.loc[y, "asylum_seekers"]) if y in situation.index else float("nan")
        elif r.measure == "sudan_situation_returned_refugees":
            value = float(returns.get(y, float("nan")))
        else:
            raise ValueError(r.measure)
        rows.append(
            {
                "measure": r.measure,
                "year": y,
                "our_value": f"{value:,.1f}" if r.measure.endswith("_pct") else f"{value:,.0f}",
                "our_rounded": round_like(value, r.headline) if value == value else None,
                "printed": r.headline,
                "source": r.source,
            }
        )
    df = pd.DataFrame(rows)
    mism = df[df["our_rounded"] != df["printed"]].reset_index(drop=True)
    mism["_merge"] = "both"
    c = Comparison("UNHCR API extract against figures printed by UNHCR", ["measure", "year"], len(df), mism)
    c.notes.append(
        "Compared at the precision of each printed figure (see `round_like`); the percentage to whole points."
    )
    c.notes.append(f"Situation countries: {', '.join(SITUATION_HOSTS)}; the report's set may differ.")
    return c, df


def read_hdx_residing(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path).rename(columns=HDX_RENAME)
    df["coo_iso"] = df["coo_iso"].replace(HDX_CODE_FIX)
    return df[["year", "coo_iso", "coa_iso", "refugees", "asylum_seekers"]]


def unhcr_checks(raw: Path = RAW, hosts: list[str] = HDX_HOSTS, year_from: int = 2010, year_to: int = 2025):
    api = read_unhcr_population(raw / FILES["unhcr_population"])
    api = api[api["coa_iso"].isin(hosts)][["year", "coo_iso", "coa_iso", "refugees", "asylum_seekers"]]
    hdx = pd.concat([read_hdx_residing(raw / f"unhcr_hdx/residing_{h.lower()}.csv") for h in hosts])
    hdx = hdx[(hdx["year"] >= year_from) & (hdx["year"] <= year_to)]
    rows = compare(api, hdx, ["year", "coo_iso", "coa_iso"], ["refugees", "asylum_seekers"], "UNHCR rows")
    rows.notes.append(
        "The HDX files write the origin codes UKN (unknown) and STA (stateless) where the API writes UNK "
        "and XXA; the check maps them before comparing."
    )
    totals = compare(
        api.groupby(["year", "coa_iso"], as_index=False)[["refugees", "asylum_seekers"]].sum(),
        hdx.groupby(["year", "coa_iso"], as_index=False)[["refugees", "asylum_seekers"]].sum(),
        ["year", "coa_iso"],
        ["refugees", "asylum_seekers"],
        "UNHCR asylum-country totals",
    )
    return rows, totals


def idmc_checks(raw: Path = RAW, year_from: int = 2010, year_to: int = 2025):
    gidd = read_idmc_conflict(raw / FILES["idmc_conflict"])
    gidd = gidd[(gidd["year"] >= year_from) & (gidd["year"] <= year_to)]
    gidd = gidd[["iso3", "year", "total_displacement"]].rename(columns={"total_displacement": "idps"})
    copy = read_unhcr_idmc(raw / FILES["unhcr_idmc"]).rename(columns={"total": "idps"})
    gidd_scope = gidd[gidd["iso3"].isin(ORIGINS)]
    copy_scope = copy[copy["iso3"].isin(ORIGINS)]
    scope = compare(gidd_scope, copy_scope, ["iso3", "year"], ["idps"], "IDMC conflict stock, seven origins")
    scope.notes.append(
        "The HDX conflict file never says 'conflict'; the match with UNHCR's republication of IDMC's "
        "conflict stocks for 2016-2024 confirms that reading. The 2010-2015 differences are between IDMC "
        "vintages: UNHCR's copy carries older figures (for example Sudan 2010, 1,624,100 against 4,800,000)."
    )
    world = compare(gidd, copy, ["iso3", "year"], ["idps"], "IDMC conflict stock, all countries")
    return scope, world


def to_markdown(c: Comparison, limit: int = 40) -> str:
    lines = [
        f"### {c.name}",
        "",
        f"- Country-years or rows compared: {c.compared:,}; matching: {c.matched:,}; "
        f"mismatching: {len(c.mismatches):,} (including rows with a non-zero value on one side only).",
        f"- Rows only in the first source: {c.only_left:,}; only in the second: {c.only_right:,} "
        "(all-zero rows that one product drops are not counted as mismatches).",
    ]
    lines += [f"- {n}" for n in c.notes]
    if len(c.mismatches):
        lines += ["", "Mismatches" + (f" (first {limit})" if len(c.mismatches) > limit else "") + ":", ""]
        show = c.mismatches.head(limit).copy()
        show["_merge"] = show["_merge"].astype(str)
        lines.append(show.to_markdown(index=False))
    return "\n".join(lines) + "\n"


def run(out: Path = CHECKS_MD) -> list[Comparison]:
    rows, totals = unhcr_checks()
    scope, world = idmc_checks()
    grid, grid_table = grid_check()
    printed, printed_table = unhcr_printed_check()
    api = read_unhcr_population(RAW / FILES["unhcr_population"])
    latest = int(api.loc[api["refugees"] > 0, "year"].max())
    text = [
        "# Checks against published figures",
        "",
        "Written by `scripts/check_totals.py` from the files pinned in `data/manifest.csv`. Both source",
        "websites refuse automated fetches, so each check uses the same figures as published through a",
        "second channel (decision B4 in `decisions.md`). Each pair comes from one database, so a match shows",
        "that the download is consistent with what the publisher distributes, not agreement between",
        "independent sources. Two checks reach figures the publishers chose to print: IDMC's GRID 2026",
        "headlines and UNHCR's Global Trends 2025 and Global Report 2025.",
        "",
        f"**Latest UNHCR year with data: {latest}.** The project uses 2010 to {latest} (decision D5).",
        "",
        "The IDMC figures in this file are from the Internal Displacement Monitoring Centre's Global",
        "Internal Displacement Database (IDMC, 2026), licensed CC BY-NC-SA 3.0 IGO; the UNHCR figures are",
        "from the UNHCR Refugee Population Statistics Database (CC BY 4.0,",
        "https://www.unhcr.org/terms-use-datasets).",
        "",
        "## UNHCR: API extract against the per-country CSVs on HDX",
        "",
        f"Asylum countries checked: {', '.join(HDX_HOSTS)}; years 2010 to {latest}.",
        "",
        to_markdown(rows),
        to_markdown(totals),
        "## UNHCR: API extract against figures printed by UNHCR",
        "",
        "unhcr.org refuses scripts, so the figures in `data/unhcr_printed_figures.csv` were read by hand",
        "from UNHCR's Global Trends 2025 web page and the Global Report 2025 Sudan situation overview (URLs",
        "and quotes in the file) and are compared at the printed precision. Sudanese refugees worldwide",
        "exclude the non-country origin codes; the situation set is UNHCR's seven neighbouring hosts.",
        "",
        to_markdown(printed),
        "All figures compared:",
        "",
        printed_table.to_markdown(index=False, disable_numparse=True),
        "",
        "## IDMC: HDX files against the headline figures printed in the GRID 2026 report",
        "",
        "The report PDF is pinned in the manifest; `data/grid2026_headline_figures.csv` transcribes its",
        "figures with page numbers and quotes. This is the one check against a figure the publisher chose",
        "to print, rather than a second copy of the database.",
        "",
        to_markdown(grid),
        "All figures compared:",
        "",
        grid_table.to_markdown(index=False),
        "",
        "## IDMC: GIDD conflict stock (HDX) against IDMC's figures as republished by UNHCR",
        "",
        to_markdown(scope),
        to_markdown(world),
        "## Outbound links that refuse scripts, checked by hand",
        "",
        "Thirteen distinct links in this repository and the case-study page refuse automated requests",
        "(unhcr.org, five; data.worldbank.org, one; ReliefWeb, three; UN News, four). All thirteen were",
        "opened by hand on 21 December 2026: each page opens, does not redirect to a home page, and",
        "carries the quoted figures or supports the timeline event's label and date. Two corrections",
        "followed, both in `data/timeline_events.csv`: the UN News story on the 24 January 2022 coup in",
        "Burkina Faso is dated 25 January 2022, so its source line now says so; and the UN News story cited",
        "for the 30 September 2022 coup could not be confirmed, so the event now cites",
        'https://news.un.org/en/story/2022/10/1129117 ("Burkina Faso: UN chief condemns any attempt to',
        'seize power by the force of arms", 1 October 2022) and its text says what that story says. The',
        "other eleven links were confirmed as they stood.",
    ]
    out.write_text("\n".join(text), encoding="utf-8", newline="\n")
    return [rows, totals, printed, grid, scope, world]

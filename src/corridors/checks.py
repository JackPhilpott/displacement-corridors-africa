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
from corridors.load import FILES, read_idmc_conflict, read_unhcr_idmc, read_unhcr_population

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
    api = read_unhcr_population(RAW / FILES["unhcr_population"])
    latest = int(api.loc[api["refugees"] > 0, "year"].max())
    text = [
        "# Checks against published figures",
        "",
        "Written by `scripts/check_totals.py` from the files pinned in `data/manifest.csv`. Both source",
        "websites refuse automated fetches, so each check uses the same figures as published through a",
        "second channel (decision B4 in `decisions.md`). Jack is asked to spot-check a few figures by hand",
        "on the websites.",
        "",
        f"**Latest UNHCR year with data: {latest}.** The project uses 2010 to {latest} (decision D5).",
        "",
        "## UNHCR: API extract against the per-country CSVs on HDX",
        "",
        f"Asylum countries checked: {', '.join(HDX_HOSTS)}; years 2010 to {latest}.",
        "",
        to_markdown(rows),
        to_markdown(totals),
        "## IDMC: GIDD conflict stock (HDX) against IDMC's figures as republished by UNHCR",
        "",
        to_markdown(scope),
        to_markdown(world),
    ]
    out.write_text("\n".join(text), encoding="utf-8", newline="\n")
    return [rows, totals, scope, world]

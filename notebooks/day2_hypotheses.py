# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: percent
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# %% [markdown]
# # Day 2: what the data says, before any visual design
#
# Plain charts, one per hypothesis, from `data/corridors.duckdb` (built by `scripts/build_duckdb.py` from
# the files pinned in `data/manifest.csv`). The measure behind every refugee figure is UNHCR's year-end
# stock of **refugees and asylum-seekers** from an origin country living in a host country (decision B2):
# "people from X living in Y at the end of the year", never a flow. Internal displacement comes from IDMC
# (conflict stock and new displacements by country and year; disaster new displacements by event, summed
# by country and year). Events are context, never causes; every association is reported as an association.
#
# The paired `.py` file is the source (jupytext percent format); this notebook is its executed copy.

# %%
import sys
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path.cwd().resolve()
if not (ROOT / "data" / "corridors.duckdb").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "src"))
from corridors import analysis as A  # noqa: E402
from corridors.countries import COASTAL_HOSTS, LAKE_CHAD_HOSTS, SAHEL_ORIGINS, name_of  # noqa: E402

FIG = ROOT / "outputs" / "figures"
TAB = ROOT / "outputs" / "tables"
FIG.mkdir(parents=True, exist_ok=True)
(TAB / "idmc").mkdir(parents=True, exist_ok=True)
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 30)
plt.rcParams.update(
    {
        "figure.dpi": 90,
        "axes.grid": True,
        "grid.alpha": 0.3,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)

con = duckdb.connect(str(ROOT / "data" / "corridors.duckdb"), read_only=True)
arcs = con.execute("SELECT * FROM arcs").df()
stock_all = con.execute(
    "SELECT year, coo_iso, coa_iso, refugees_and_asylum_seekers FROM unhcr_stock WHERE coa_iso <> coo_iso"
).df()
stock_all_names = con.execute("SELECT DISTINCT coa_iso, coa_name FROM unhcr_stock").df()
internal = con.execute("SELECT * FROM internal_vs_abroad ORDER BY iso3, year").df()
load = con.execute("SELECT * FROM hosting_load").df()
returns = con.execute("SELECT * FROM returns").df()
ucdp = con.execute("SELECT * FROM ucdp_country_year").df()
LATEST = int(arcs["year"].max())
UNHCR_NAMES = dict(zip(stock_all_names["coa_iso"], stock_all_names["coa_name"], strict=True))


def nm(iso3):
    """A short country name: the project's own list first, then UNHCR's name."""
    return name_of(iso3) if name_of(iso3) != iso3 else UNHCR_NAMES.get(iso3, iso3)


print(f"arcs: {len(arcs):,} origin-host-year rows, {arcs['year'].min()}-{LATEST}")


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG / f"{name}.png", dpi=110)


def fmt(n):
    return f"{int(round(n)):,}"


# %% [markdown]
# ## The three crises at a glance
#
# People from each origin group living abroad at year end (all hosts). The Sudan line is the 2023 war;
# the Sahel line is Mali from 2012, then Burkina Faso and Niger; Lake Chad is Nigeria, with Chad and
# Cameroon as origins adding little.

# %%
by_crisis = arcs.groupby(["year", "crisis"])["refugees_and_asylum_seekers"].sum().unstack().fillna(0)
fig, ax = plt.subplots(figsize=(8, 4))
by_crisis.plot(ax=ax, marker="o", ms=3)
ax.set_ylabel("people living abroad at year end")
ax.set_title("Refugees and asylum-seekers from the seven origins, by crisis group")
save(fig, "00_by_crisis")
by_crisis.astype(int)

# %%
by_origin = (
    arcs.groupby(["year", "coo_iso"])["refugees_and_asylum_seekers"].sum().unstack().fillna(0).astype(int)
)
by_origin.loc[[2010, 2015, 2020, 2023, 2024, LATEST]]

# %% [markdown]
# ## H1. Spreading: do Sahel refugees reach the coastal states over time?
#
# Share of people from Mali, Burkina Faso and Niger living in Côte d'Ivoire, Ghana, Togo and Benin, by
# year. The second panel shows who is in the coastal states: almost entirely people from Burkina Faso.

# %%
h1 = A.share_hosted_in(arcs, SAHEL_ORIGINS, COASTAL_HOSTS)
h1_bfa = A.share_hosted_in(arcs, ["BFA"], COASTAL_HOSTS)
coastal_by_origin = (
    arcs[arcs["coa_iso"].isin(COASTAL_HOSTS) & arcs["coo_iso"].isin(SAHEL_ORIGINS)]
    .groupby(["year", "coo_iso"])["refugees_and_asylum_seekers"]
    .sum()
    .unstack()
    .reindex(range(2010, LATEST + 1))
    .fillna(0)
)
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].plot(h1["year"], 100 * h1["share"], marker="o", label="all three Sahel origins")
axes[0].plot(h1_bfa["year"], 100 * h1_bfa["share"], marker="s", label="Burkina Faso only")
axes[0].set_ylabel("% living in CIV, GHA, TGO or BEN")
axes[0].set_title("H1: share of Sahel refugees hosted in coastal states")
axes[0].legend()
coastal_by_origin.plot.bar(stacked=True, ax=axes[1], width=0.8)
axes[1].set_title("People from the Sahel living in the four coastal states")
axes[1].set_ylabel("people")
save(fig, "01_h1_coastal_share")
h1_out = h1.merge(h1_bfa[["year", "share"]].rename(columns={"share": "share_bfa"}), on="year")
h1_out.to_csv(TAB / "h1_coastal_share.csv", index=False)
h1_out.assign(
    share=lambda d: (100 * d["share"]).round(1), share_bfa=lambda d: (100 * d["share_bfa"]).round(1)
)

# %% [markdown]
# Where the Sahel's refugees live, by host, at four points. The "south" the plan expected is real but
# small: the bulk is still in the Sahel's own neighbours (Mauritania, Niger, Mali, Burkina Faso).

# %%
sahel_hosts = (
    arcs[arcs["coo_iso"].isin(SAHEL_ORIGINS)]
    .groupby(["year", "coa_iso"])["refugees_and_asylum_seekers"]
    .sum()
    .unstack()
    .fillna(0)
)
top_hosts = sahel_hosts.loc[LATEST].sort_values(ascending=False).head(10).index
tbl = sahel_hosts.loc[[2012, 2016, 2020, 2023, LATEST], top_hosts].astype(int)
tbl.columns = [f"{c} {nm(c)}" for c in tbl.columns]
tbl.T

# %% [markdown]
# ## H2. Stalling: do refugee numbers from Nigeria rise fast around 2013-15 and then plateau?
#
# People from Nigeria living in Niger, Cameroon and Chad, by year, with the year-on-year change.

# %%
h2 = A.corridor_series(arcs, "NGA", LAKE_CHAD_HOSTS)
h2_ref = A.corridor_series(arcs, "NGA", LAKE_CHAD_HOSTS, value="refugees")
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
for h in LAKE_CHAD_HOSTS:
    axes[0].plot(h2["year"], h2[h], marker="o", ms=3, label=f"{nm(h)}")
axes[0].set_title("H2: people from Nigeria living in each Lake Chad neighbour")
axes[0].set_ylabel("refugees and asylum-seekers")
axes[0].legend()
chg = h2.set_index("year").diff()
chg.plot.bar(ax=axes[1], width=0.8)
axes[1].set_title("Change from the previous year")
axes[1].set_ylabel("people")
save(fig, "02_h2_nigeria_hosts")
h2.to_csv(TAB / "h2_nigeria_in_lake_chad_hosts.csv", index=False)
h2.set_index("year")

# %%
# Average yearly change in two periods: the rise (2013-2016) and after (2016 to the latest year).
s = h2.set_index("year")
periods = {"2013-2016": (2013, 2016), f"2016-{LATEST}": (2016, LATEST)}
rows = []
for h in LAKE_CHAD_HOSTS:
    for label, (a, b) in periods.items():
        rows.append(
            {"host": nm(h), "period": label, "change_per_year": (s.loc[b, h] - s.loc[a, h]) / (b - a)}
        )
h2_periods = (
    pd.DataFrame(rows).pivot(index="host", columns="period", values="change_per_year").round(0).astype(int)
)
h2_periods

# %% [markdown]
# ## H3. Exploding: is the 2023 Sudan war the largest single change in the whole period?
#
# Year-on-year change in every origin-host stock. A change is net (arrivals minus returns, resettlement,
# naturalisation, deaths and verification exercises), so it is "change in stock", never arrivals. First
# among the seven origins, then against every origin-host pair in UNHCR's global data.

# %%
changes = A.year_on_year_change(arcs)
top = A.rank_changes(changes, 12).copy()
top["pair"] = top["coo_iso"].map(name_of) + " → " + top["coa_iso"].map(name_of)
top[["year", "pair", "previous", "stock", "change"]].astype({"previous": int, "stock": int, "change": int})

# %%
sdn = changes[changes["coo_iso"] == "SDN"].copy()
sdn_hosts = sdn[sdn["year"] >= 2022].pivot(index="year", columns="coa_iso", values="change").fillna(0)
sdn_hosts = sdn_hosts[sdn_hosts.abs().max().sort_values(ascending=False).index[:8]].astype(int)
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
hist = changes[changes["coo_iso"] != "SDN"]
axes[0].hist(hist["change"].clip(-50000, 50000), bins=60, alpha=0.7, label="every other origin-host pair")
for _, r in sdn[(sdn["coa_iso"] == "TCD") & (sdn["year"] >= 2023)].iterrows():
    axes[0].axvline(min(r["change"], 50000), color="C3", ls="--")
axes[0].set_title(
    "H3: yearly change in every origin-host pair\n(clipped at ±50,000; red = Sudan → Chad, 2023-25)",
    fontsize=10,
)
axes[0].set_xlabel("change in stock from the previous year")
axes[0].set_yscale("log")
sdn_hosts.rename(columns=name_of).plot.bar(ax=axes[1], width=0.85)
axes[1].set_title("Change in Sudanese refugees by host, 2022 onwards", fontsize=10)
axes[1].set_ylabel("people")
axes[1].legend(fontsize=7, ncol=2)
save(fig, "03_h3_sudan_changes")
top[["year", "coo_iso", "coa_iso", "previous", "stock", "change"]].to_csv(
    TAB / "h3_largest_yearly_changes.csv", index=False
)
sdn_hosts

# %%
# Where does Sudan → Chad 2023 rank among every origin-host pair in the world, 2011-latest?
# Rows whose origin is "unknown" (UNK) or "stateless" (XXA) are not countries and are left out.
world = A.year_on_year_change(stock_all[~stock_all["coo_iso"].isin(["UNK", "XXA"])])
world_top = A.rank_changes(world, 15).copy()
world_top["pair"] = world_top["coo_iso"] + " → " + world_top["coa_iso"]
rank = (
    int(
        (
            world["change"]
            > world.loc[
                (world.coo_iso == "SDN") & (world.coa_iso == "TCD") & (world.year == 2023), "change"
            ].iloc[0]
        ).sum()
    )
    + 1
)
print(f"Sudan → Chad 2023 ranks {rank} of {len(world):,} pair-years worldwide, 2011-{LATEST}")
world_top[["year", "pair", "previous", "stock", "change"]].astype(
    {"previous": int, "stock": int, "change": int}
)

# %% [markdown]
# Sudan's share of the whole period's net increase, and the Sudan → Chad corridor alone.

# %%
tot = arcs.groupby("year")["refugees_and_asylum_seekers"].sum()
net_increase = tot.loc[LATEST] - tot.loc[2010]
sdn_tcd = arcs[(arcs.coo_iso == "SDN") & (arcs.coa_iso == "TCD")].set_index("year")[
    "refugees_and_asylum_seekers"
]
sdn_all = arcs[arcs.coo_iso == "SDN"].groupby("year")["refugees_and_asylum_seekers"].sum()
print(
    f"All seven origins, people abroad: {fmt(tot.loc[2010])} (2010) → {fmt(tot.loc[LATEST])} ({LATEST}); net increase {fmt(net_increase)}"
)
print(
    f"Sudan, all hosts: {fmt(sdn_all.loc[2022])} (2022) → {fmt(sdn_all.loc[LATEST])} ({LATEST}): +{fmt(sdn_all.loc[LATEST] - sdn_all.loc[2022])}, {100 * (sdn_all.loc[LATEST] - sdn_all.loc[2022]) / net_increase:.0f}% of the period's net increase"
)
print(
    f"Sudan → Chad: {fmt(sdn_tcd.loc[2022])} (2022) → {fmt(sdn_tcd.loc[LATEST])} ({LATEST}): +{fmt(sdn_tcd.loc[LATEST] - sdn_tcd.loc[2022])}"
)

# %% [markdown]
# ### Returned refugees (a table, never arcs)
#
# UNHCR counts returns during the year separately from the year-end stock. Sudanese returns by the country
# returned from. 2025 is the year to note: large returns from Egypt and South Sudan while the stock in Chad
# still rose.

# %%
sdn_ret = returns[returns.coo_iso == "SDN"].pivot_table(
    index="year", columns="coa_iso", values="returned_refugees", aggfunc="sum", fill_value=0
)
sdn_ret = sdn_ret[sdn_ret.sum().sort_values(ascending=False).index[:8]].astype(int)
sdn_ret.to_csv(TAB / "sudan_returned_refugees_by_country_returned_from.csv")
sdn_ret.rename(columns=name_of)

# %% [markdown]
# ## H4. What the arcs hide: how many people are displaced inside each country for every one abroad?
#
# IDMC's conflict IDP stock divided by UNHCR's stock abroad, by origin and year. IDMC's figures are
# licensed CC BY-NC-SA 3.0 IGO (see `outputs/tables/idmc/LICENCE.md`).

# %%
h4 = A.idps_per_refugee(internal)
wide = h4.pivot(index="year", columns="iso3", values="idps_per_refugee")
fig, ax = plt.subplots(figsize=(9, 4.5))
for c in wide.columns:
    ax.plot(wide.index, wide[c], marker="o", ms=3, label=nm(c))
ax.axhline(1, color="grey", ls=":")
ax.set_yscale("log")
ax.set_ylabel("conflict IDPs per person abroad (log scale)")
ax.set_title("H4: internally displaced people for every refugee or asylum-seeker abroad")
ax.legend(ncol=4, fontsize=8)
save(fig, "04_h4_idps_per_refugee")
h4.to_csv(TAB / "idmc" / "h4_idps_per_refugee.csv", index=False)
wide.round(1)

# %%
summary = (
    h4.dropna(subset=["idps_per_refugee"])
    .groupby("iso3")["idps_per_refugee"]
    .agg(["min", "median", "max"])
    .round(1)
)
summary["latest"] = wide.loc[LATEST].round(1)
summary["country"] = summary.index.map(name_of)
summary

# %% [markdown]
# ## H6. Conflict versus disaster: do disasters move people within their country while conflict pushes
# them across borders?
#
# New internal displacements per year, split by IDMC into conflict and disasters, beside the change in
# the stock abroad in the same year. The 2024 floods are the test case: Niger, Chad and Nigeria.

# %%
h6 = A.conflict_vs_disaster(internal)
h6.to_csv(TAB / "idmc" / "h6_conflict_disaster_abroad.csv", index=False)
fig, axes = plt.subplots(2, 4, figsize=(14, 6.5), sharex=True)
for ax, iso in zip(axes.flat, h6["iso3"].unique(), strict=False):
    d = h6[h6.iso3 == iso].set_index("year")
    ax.bar(d.index, d["idps_conflict_new"].fillna(0), color="C3", label="new IDPs: conflict")
    ax.bar(
        d.index,
        d["idps_disaster_new"].fillna(0),
        bottom=d["idps_conflict_new"].fillna(0),
        color="C0",
        label="new IDPs: disasters",
    )
    ax.plot(d.index, d["abroad_change"], color="k", marker="o", ms=3, label="change in stock abroad")
    ax.set_title(nm(iso))
    ax.ticklabel_format(axis="y", style="plain")
axes.flat[0].legend(fontsize=7)
axes.flat[-1].axis("off")
fig.suptitle(
    "H6: new internal displacements (conflict red, disaster blue) and the change in the stock abroad (black)"
)
save(fig, "06_h6_conflict_vs_disaster")
floods = h6[(h6.year == 2024) & h6.iso3.isin(["NER", "TCD", "NGA", "CMR", "MLI"])][
    ["iso3", "year", "idps_conflict_new", "idps_disaster_new", "abroad", "abroad_change"]
]
floods

# %%
# Association across all country-years: rank correlation of each kind of new internal displacement with
# the same year's change in the stock abroad. Descriptive only.
valid = h6.dropna(subset=["abroad_change"])
rows = []
for iso, d in [("all", valid)] + [(i, valid[valid.iso3 == i]) for i in valid.iso3.unique()]:
    rows.append(
        {
            "country": "all seven" if iso == "all" else nm(iso),
            "n": len(d),
            "spearman_conflict_new_vs_abroad_change": round(
                A.spearman(d["idps_conflict_new"], d["abroad_change"]), 2
            ),
            "spearman_disaster_new_vs_abroad_change": round(
                A.spearman(d["idps_disaster_new"], d["abroad_change"]), 2
            ),
        }
    )
assoc = pd.DataFrame(rows)
assoc.to_csv(TAB / "idmc" / "h6_rank_correlations.csv", index=False)
assoc

# %%
# The same, within-country: does a year with more new conflict displacement than usual also see a bigger
# rise abroad than usual? Demeaned by country before ranking.
dm = valid.copy()
for c in ["idps_conflict_new", "idps_disaster_new", "abroad_change"]:
    dm[c] = dm[c].fillna(0) - dm.groupby("iso3")[c].transform(lambda s: s.fillna(0).mean())
print(
    "within-country (demeaned) Spearman, conflict:",
    round(A.spearman(dm["idps_conflict_new"], dm["abroad_change"]), 2),
)
print(
    "within-country (demeaned) Spearman, disaster:",
    round(A.spearman(dm["idps_disaster_new"], dm["abroad_change"]), 2),
)

# %% [markdown]
# ## Hosting load: refugees per 1,000 residents, by host and year
#
# Two measures: everyone a country hosts (all origins) and the part from the seven origins. World Bank
# population, same year.

# %%
hosts_of_interest = ["TCD", "MRT", "LBY", "SSD", "NER", "CMR", "EGY", "ETH", "CIV", "TGO", "UGA"]
lw = load[load.coa_iso.isin(hosts_of_interest)].pivot(
    index="year", columns="coa_iso", values="per_1000_all_origins"
)
fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
for c in lw.columns:
    axes[0].plot(lw.index, lw[c], marker="o", ms=3, label=nm(c))
axes[0].set_ylabel("refugees and asylum-seekers per 1,000 residents (all origins)")
axes[0].set_title("Hosting load over time, selected hosts")
axes[0].legend(ncol=3, fontsize=7)
top10 = A.top_hosts(load, LATEST, "per_1000_all_origins", 15)
axes[1].barh(
    top10["coa_iso"].map(name_of)[::-1], top10["per_1000_all_origins"][::-1], color="C7", label="all origins"
)
axes[1].barh(
    top10["coa_iso"].map(name_of)[::-1],
    top10["per_1000_scope_origins"][::-1],
    color="C1",
    label="from the seven origins",
)
axes[1].set_title(f"The 15 heaviest hosting loads in the world, {LATEST}")
axes[1].set_xlabel("per 1,000 residents")
axes[1].legend()
save(fig, "07_hosting_load")
top10[
    [
        "coa_iso",
        "coa_name",
        "hosted_all_origins",
        "hosted_from_scope_origins",
        "population",
        "per_1000_all_origins",
        "per_1000_scope_origins",
    ]
].to_csv(TAB / f"hosting_load_top15_{LATEST}.csv", index=False)
top10[
    [
        "coa_name",
        "hosted_all_origins",
        "hosted_from_scope_origins",
        "population",
        "per_1000_all_origins",
        "per_1000_scope_origins",
    ]
].round(1)

# %%
# The region's hosts over time (from the seven origins only), per 1,000 residents.
reg = (
    load[load.coa_iso.isin(hosts_of_interest)]
    .pivot(index="year", columns="coa_iso", values="per_1000_scope_origins")
    .round(1)
)
reg.to_csv(TAB / "hosting_load_region_per_1000.csv")
reg.loc[[2010, 2015, 2020, 2023, 2024, LATEST]]

# %% [markdown]
# ## Context: conflict deaths (UCDP GED) beside the change in the stock abroad
#
# Context, not cause: the rank correlation between UCDP best-estimate deaths in an origin country and
# the same year's change in its stock abroad, across country-years.

# %%
ctx = internal.merge(ucdp, on=["iso3", "year"], how="left")
ctx["abroad_change"] = ctx.groupby("iso3")["abroad"].diff()
ctx = ctx.dropna(subset=["abroad_change"])
ctx["deaths_best"] = ctx["deaths_best"].fillna(0)
print(
    "Spearman, UCDP deaths vs change abroad, all country-years:",
    round(A.spearman(ctx["deaths_best"], ctx["abroad_change"]), 2),
)
dmc = ctx.copy()
for c in ["deaths_best", "abroad_change"]:
    dmc[c] = dmc[c] - dmc.groupby("iso3")[c].transform("mean")
print("within-country (demeaned):", round(A.spearman(dmc["deaths_best"], dmc["abroad_change"]), 2))
ucdp_wide = (
    ucdp.pivot(index="year", columns="iso3", values="deaths_best").loc[2010:LATEST].fillna(0).astype(int)
)
ucdp_wide.to_csv(TAB / "ucdp_deaths_by_origin_year.csv")
ucdp_wide

# %% [markdown]
# ## Verdicts
#
# Written in `docs/findings_day2.md` from the numbers above.

"""Load the raw downloads into DuckDB (data/corridors.duckdb) and write the boundaries as GeoParquet.

Every reader is a plain function from a path to a tidy pandas DataFrame, so each can be unit-tested on
a small file. `build()` checks every raw file against the manifest first, then loads them all.

Column conventions: ISO 3166-1 alpha-3 codes in `iso3`, `coo_iso` (country of origin) and `coa_iso`
(country of asylum); integer counts with 0 for UNHCR's '-' and '0' strings; one row per key.
"""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

import duckdb
import pandas as pd
import yaml

from corridors.countries import CRISIS_OF_ORIGIN, ORIGINS
from corridors.download import MANIFEST, RAW, ROOT, read_manifest, unpinned_files

DB = ROOT / "data" / "corridors.duckdb"
INTERIM = ROOT / "data" / "interim"
COUNTRIES_PARQUET = INTERIM / "countries.parquet"
CONFIG = ROOT / "config.yml"

FILES = {
    "unhcr_population": "unhcr/population_2010_2025.csv",
    "unhcr_solutions": "unhcr/solutions_2010_2025.csv",
    "unhcr_idmc": "unhcr/idmc_2010_2025.csv",
    "idmc_conflict": "idmc/idmc_conflict_global.csv",
    "idmc_disasters": "idmc/idmc_disasters_global.csv",
    "worldbank": "worldbank/API_SP.POP.TOTL.zip",
    "ucdp": "ucdp/ged261-csv.zip",
    "boundaries": "boundaries/ne_50m_admin_0_countries.zip",
}

# UCDP names its countries; these are the seven origins.
UCDP_COUNTRY_TO_ISO = {
    "Mali": "MLI",
    "Burkina Faso": "BFA",
    "Niger": "NER",
    "Nigeria": "NGA",
    "Chad": "TCD",
    "Cameroon": "CMR",
    "Sudan": "SDN",
}

UNHCR_COUNTS = [
    "refugees",
    "asylum_seekers",
    "oip",
    "idps",
    "returned_refugees",
    "returned_idps",
    "stateless",
    "ooc",
    "hst",
]


# ---------------------------------------------------------------- pure helpers


def to_count(series: pd.Series) -> pd.Series:
    """UNHCR writes '-' for not applicable and '0' for zero; both become 0. Everything else is an int."""
    s = series.replace({"-": 0, "": 0}).fillna(0)
    return pd.to_numeric(s, errors="raise").astype("int64")


def read_unhcr_population(path: Path) -> pd.DataFrame:
    """End-year stocks by origin and asylum country from the API extract."""
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    out = pd.DataFrame(
        {
            "year": df["year"].astype(int),
            "coo_iso": df["coo_iso"],
            "coo_name": df["coo_name"],
            "coa_iso": df["coa_iso"],
            "coa_name": df["coa_name"],
        }
    )
    for c in UNHCR_COUNTS:
        out[c] = to_count(df[c]) if c in df else 0
    out["refugees_and_asylum_seekers"] = out["refugees"] + out["asylum_seekers"]
    return out


def read_unhcr_solutions(path: Path) -> pd.DataFrame:
    """Returned refugees, resettlement, naturalisation and returned IDPs during the year."""
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    out = pd.DataFrame(
        {
            "year": df["year"].astype(int),
            "coo_iso": df["coo_iso"],
            "coo_name": df["coo_name"],
            "coa_iso": df["coa_iso"],
            "coa_name": df["coa_name"],
        }
    )
    for c in ["returned_refugees", "resettlement", "naturalisation", "returned_idps"]:
        out[c] = to_count(df[c]) if c in df else 0
    return out


def read_unhcr_idmc(path: Path) -> pd.DataFrame:
    """IDMC's conflict IDP stocks as republished by UNHCR (cross-check only)."""
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    return pd.DataFrame(
        {"year": df["year"].astype(int), "iso3": df["coo_iso"], "total": to_count(df["total"])}
    )


def read_idmc_conflict(path: Path) -> pd.DataFrame:
    """IDMC conflict and violence: new displacements and year-end stock by country and year."""
    df = pd.read_csv(path)
    out = df.rename(columns={"country_name": "country"})[
        ["iso3", "country", "year", "new_displacement", "total_displacement"]
    ].copy()
    out["year"] = out["year"].astype(int)
    return out


def read_idmc_disasters(path: Path) -> pd.DataFrame:
    """IDMC disaster displacement by event: new displacements, and the year-end stock where IDMC gives one."""
    df = pd.read_csv(path)
    cols = [
        "iso3",
        "country_name",
        "year",
        "start_date",
        "event_name",
        "hazard_category_name",
        "hazard_type_name",
        "new_displacement",
        "total_displacement",
    ]
    out = df[cols].rename(columns={"country_name": "country"}).copy()
    out["year"] = out["year"].astype(int)
    return out


def idmc_disasters_by_year(events: pd.DataFrame) -> pd.DataFrame:
    """Disaster new displacements and stock summed to country and year.

    IDMC's stock figure for disasters is given on the event rows (one per country-year for most
    countries since 2019), so summing it over events gives the country-year stock; it is NaN before
    IDMC started reporting disaster stocks.
    """
    g = events.groupby(["iso3", "country", "year"], as_index=False).agg(
        new_displacement=("new_displacement", "sum"),
        total_displacement=("total_displacement", lambda s: s.sum(min_count=1)),
        events=("event_name", "count"),
    )
    return g


def read_worldbank_population(path: Path) -> pd.DataFrame:
    """World Bank SP.POP.TOTL from the bulk zip, long: iso3, year, population. Aggregates are kept."""
    with zipfile.ZipFile(path) as z:
        name = next(n for n in z.namelist() if n.startswith("API_"))
        raw = z.read(name).decode("utf-8-sig")
    df = pd.read_csv(io.StringIO(raw), skiprows=4)
    years = [c for c in df.columns if c.isdigit()]
    long = df.melt(
        id_vars=["Country Name", "Country Code"], value_vars=years, var_name="year", value_name="population"
    )
    long = long.dropna(subset=["population"])
    return pd.DataFrame(
        {
            "iso3": long["Country Code"],
            "country": long["Country Name"],
            "year": long["year"].astype(int),
            "population": long["population"].astype("int64"),
        }
    )


def read_ucdp_events(path: Path, countries: dict[str, str] = UCDP_COUNTRY_TO_ISO) -> pd.DataFrame:
    """UCDP GED events in the named countries: one row per event with the best death estimate."""
    with zipfile.ZipFile(path) as z:
        name = next(n for n in z.namelist() if n.endswith(".csv"))
        with z.open(name) as f:
            cols = [
                "id",
                "year",
                "type_of_violence",
                "country",
                "adm_1",
                "latitude",
                "longitude",
                "date_start",
                "deaths_civilians",
                "best",
            ]
            df = pd.read_csv(f, usecols=cols, low_memory=False)
    df = df[df["country"].isin(countries)].copy()
    df["iso3"] = df["country"].map(countries)
    df["year"] = df["year"].astype(int)
    return df.reset_index(drop=True)


def ucdp_country_year(events: pd.DataFrame) -> pd.DataFrame:
    return events.groupby(["iso3", "year"], as_index=False).agg(
        events=("id", "count"), deaths_best=("best", "sum"), deaths_civilians=("deaths_civilians", "sum")
    )


def read_boundaries(path: Path):
    """Natural Earth admin 0 as a GeoDataFrame with iso3, name and a representative point."""
    import geopandas as gpd

    gdf = gpd.read_file(f"zip://{path}")
    iso = gdf["ISO_A3"].where(gdf["ISO_A3"] != "-99", gdf["ADM0_A3"])
    out = gpd.GeoDataFrame(
        {"iso3": iso, "name": gdf["NAME"], "name_long": gdf["NAME_LONG"], "continent": gdf["CONTINENT"]},
        geometry=gdf.geometry,
        crs=gdf.crs,
    )
    pts = largest_part(out.geometry).representative_point()
    out["lon"] = pts.x
    out["lat"] = pts.y
    return out


def largest_part(geoms):
    """The largest polygon of each (multi)polygon, so a country's point sits on its mainland
    (Natural Earth's Norway would otherwise get a point on Svalbard)."""

    def pick(g):
        if g.geom_type == "MultiPolygon":
            return max(g.geoms, key=lambda part: part.area)
        return g

    return geoms.apply(pick)


# ---------------------------------------------------------------- build


def scope() -> dict:
    return yaml.safe_load(CONFIG.read_text(encoding="utf-8"))["scope"]


def build(db_path: Path = DB, raw: Path = RAW) -> None:
    """Check the manifest, load every source into DuckDB and write the countries GeoParquet."""
    manifest = read_manifest(MANIFEST)
    bad = unpinned_files(list(FILES.values()), manifest, raw)
    if bad:
        raise SystemExit(f"these raw files are missing or don't match data/manifest.csv: {bad}")

    INTERIM.mkdir(parents=True, exist_ok=True)
    gdf = read_boundaries(raw / FILES["boundaries"])
    gdf.to_parquet(COUNTRIES_PARQUET, index=False)
    countries = pd.DataFrame(gdf.drop(columns="geometry"))

    sc = scope()
    origins = pd.DataFrame({"iso3": ORIGINS})
    origins["crisis"] = origins["iso3"].map(CRISIS_OF_ORIGIN)
    assert sorted(origins["iso3"]) == sorted(sc["origins"]), "config.yml scope differs from countries.py"

    frames = {
        "unhcr_stock": read_unhcr_population(raw / FILES["unhcr_population"]),
        "unhcr_solutions": read_unhcr_solutions(raw / FILES["unhcr_solutions"]),
        "unhcr_idmc_copy": read_unhcr_idmc(raw / FILES["unhcr_idmc"]),
        "idmc_conflict": read_idmc_conflict(raw / FILES["idmc_conflict"]),
        "idmc_disaster_events": read_idmc_disasters(raw / FILES["idmc_disasters"]),
        "population": read_worldbank_population(raw / FILES["worldbank"]),
        "ucdp_events": read_ucdp_events(raw / FILES["ucdp"]),
        "countries": countries,
        "origins": origins,
    }
    frames["idmc_disasters"] = idmc_disasters_by_year(frames["idmc_disaster_events"])
    frames["ucdp_country_year"] = ucdp_country_year(frames["ucdp_events"])

    db_path.unlink(missing_ok=True)
    Path(str(db_path) + ".wal").unlink(missing_ok=True)
    con = duckdb.connect(str(db_path))
    try:
        for name, df in frames.items():
            con.register("_df", df)
            con.execute(f"CREATE TABLE {name} AS SELECT * FROM _df")
            con.unregister("_df")
        con.execute(VIEWS.format(year_from=sc["year_from"], year_to=sc["year_to"]))
    finally:
        con.close()


VIEWS = """
-- Arcs: people from an in-scope origin living in another country at year end.
CREATE VIEW arcs AS
SELECT s.year, s.coo_iso, s.coo_name, o.crisis, s.coa_iso, s.coa_name,
       s.refugees, s.asylum_seekers, s.refugees_and_asylum_seekers
FROM unhcr_stock s JOIN origins o ON o.iso3 = s.coo_iso
WHERE s.coa_iso <> s.coo_iso AND s.refugees_and_asylum_seekers > 0
  AND s.year BETWEEN {year_from} AND {year_to};

-- Returned refugees by origin and the country they returned from (a table, never arcs).
CREATE VIEW returns AS
SELECT r.year, r.coo_iso, r.coo_name, r.coa_iso, r.coa_name, r.returned_refugees
FROM unhcr_solutions r JOIN origins o ON o.iso3 = r.coo_iso
WHERE r.returned_refugees > 0 AND r.year BETWEEN {year_from} AND {year_to};

-- Hosting load: everyone a country hosts (all origins) and the part from the seven origins,
-- per 1,000 residents in the same year.
CREATE VIEW hosting_load AS
WITH hosted AS (
  SELECT year, coa_iso, coa_name,
         SUM(refugees_and_asylum_seekers) AS hosted_all_origins,
         SUM(CASE WHEN coo_iso IN (SELECT iso3 FROM origins) THEN refugees_and_asylum_seekers ELSE 0 END)
           AS hosted_from_scope_origins
  FROM unhcr_stock WHERE coa_iso <> coo_iso AND year BETWEEN {year_from} AND {year_to}
  GROUP BY year, coa_iso, coa_name)
SELECT h.*, p.population,
       1000.0 * h.hosted_all_origins / p.population AS per_1000_all_origins,
       1000.0 * h.hosted_from_scope_origins / p.population AS per_1000_scope_origins
FROM hosted h LEFT JOIN population p ON p.iso3 = h.coa_iso AND p.year = h.year;

-- Internal versus cross-border, by origin country and year.
CREATE VIEW internal_vs_abroad AS
WITH abroad AS (
  SELECT year, coo_iso AS iso3, SUM(refugees_and_asylum_seekers) AS abroad
  FROM arcs GROUP BY year, coo_iso)
SELECT o.iso3, o.crisis, y.year,
       a.abroad,
       c.total_displacement AS idps_conflict_stock,
       c.new_displacement   AS idps_conflict_new,
       d.total_displacement AS idps_disaster_stock,
       d.new_displacement   AS idps_disaster_new
FROM origins o
CROSS JOIN (SELECT DISTINCT year FROM unhcr_stock WHERE year BETWEEN {year_from} AND {year_to}) y
LEFT JOIN abroad a ON a.iso3 = o.iso3 AND a.year = y.year
LEFT JOIN idmc_conflict c ON c.iso3 = o.iso3 AND c.year = y.year
LEFT JOIN idmc_disasters d ON d.iso3 = o.iso3 AND d.year = y.year;
"""

"""Write the small JSON files behind the case-study page (case_study/data/).

Reads data/corridors.duckdb (scripts/build_duckdb.py) and the GeoParquet boundaries, and writes:

    arcs.json          Sudanese refugees and asylum-seekers by host and year-end, 2021 to 2025, with
                       the host's population and the stock per 1,000 residents (hero)
    countries.json     Natural Earth country outlines around Africa, simplified (hero)
    hidden.json        new disaster and conflict displacements beside the change abroad (section 2)
    burkina.json       people from Burkina Faso by host, 2021 to 2025 (section 3)
    lakechad.json      Nigerians in Niger, Cameroon and Chad, 2014 to 2025 (section 4)
    association.json   country-years with rank correlations and bootstrap intervals (section 5)
    timeline.json      the dated, sourced events of data/timeline_events.csv (section 6)
    returns.json       returns to South Sudan from Sudan (section 7)

Every number is read from the database, never typed here. hidden.json and association.json carry
IDMC-derived figures (CC BY-NC-SA 3.0 IGO, decision B13); the file says so in its meta.

Usage:  python scripts/build_visual_data.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import duckdb
import geopandas as gpd
import pandas as pd
from shapely.geometry import mapping

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from corridors import stats  # noqa: E402
from corridors.countries import ORIGINS, name_of  # noqa: E402

DB = ROOT / "data" / "corridors.duckdb"
GEO = ROOT / "data" / "interim" / "countries.parquet"
EVENTS = ROOT / "data" / "timeline_events.csv"
DEST = ROOT / "case_study" / "data"

UNHCR = {
    "credit": "UNHCR Refugee Population Statistics Database",
    "url": "https://www.unhcr.org/refugee-statistics/",
    "terms": "https://www.unhcr.org/terms-use-datasets",
    "licence": "CC BY 4.0, except where otherwise provided",
    "measure": "refugees and asylum-seekers, year-end stock",
}
IDMC = {
    "credit": "IDMC Global Internal Displacement Database (GIDD), GRID 2026 release",
    "url": "https://www.internal-displacement.org/database/displacement-data/",
    "licence": "CC BY-NC-SA 3.0 IGO",
}
UCDP = {
    "credit": "UCDP Georeferenced Event Dataset 26.1",
    "url": "https://ucdp.uu.se/downloads/",
    "licence": "CC BY 4.0",
}
WB = {
    "credit": "World Bank, World Development Indicators (SP.POP.TOTL)",
    "url": "https://data.worldbank.org/indicator/SP.POP.TOTL",
    "licence": "CC BY 4.0",
}
NE = {
    "credit": "Natural Earth 1:50m Admin 0 countries",
    "url": "https://www.naturalearthdata.com/",
    "licence": "public domain",
}

HERO_ORIGIN = "SDN"
HERO_YEARS = (2022, 2025)
HERO_MIN = 1000
BBOX = (-25.0, -36.0, 62.0, 60.0)  # lon0, lat0, lon1, lat1: Africa, the Middle East, most of Europe
SIMPLIFY_DEG = 0.03


def num(x):
    """Plain ints for whole numbers, None for missing: small files, no NaN in JSON."""
    if x is None or pd.isna(x):
        return None
    f = float(x)
    return int(f) if f.is_integer() else round(f, 4)


def write(name: str, obj) -> None:
    DEST.mkdir(parents=True, exist_ok=True)
    p = DEST / name
    p.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{name:18s} {p.stat().st_size:>9,} bytes")


def points(con) -> dict[str, dict]:
    df = con.execute("select iso3, name, lon, lat from countries").df()
    return {
        r.iso3: {
            "name": name_of(r.iso3) if r.iso3 in ORIGINS else r.name,
            "lon": round(r.lon, 3),
            "lat": round(r.lat, 3),
        }
        for r in df.itertuples()
    }


def arcs(con, pts) -> dict:
    y0, y1 = HERO_YEARS
    df = con.execute(
        """
        select a.year, a.coa_iso, a.coa_name, a.refugees_and_asylum_seekers v, a.refugees r, p.population pop
        from arcs a left join population p on p.iso3 = a.coa_iso and p.year = a.year
        where a.coo_iso = ? and a.year between ? and ? and a.coa_iso not in ('UNK', 'XXA')
        """,
        [HERO_ORIGIN, y0 - 1, y1],
    ).df()
    keep = df[(df.year >= y0) & (df.v >= HERO_MIN)].coa_iso.unique()
    df = df[df.coa_iso.isin(keep) & df.coa_iso.isin(pts)].copy()
    prev = df.set_index(["coa_iso", "year"]).v
    rows = []
    for r in df[df.year >= y0].sort_values(["year", "v"], ascending=[True, False]).itertuples():
        last = prev.get((r.coa_iso, r.year - 1))
        rows.append(
            {
                "year": int(r.year),
                "coa": r.coa_iso,
                "v": num(r.v),
                "r": num(r.r),
                "prev": num(last),
                "pop": num(r.pop),
                "per1000": None if pd.isna(r.pop) or r.pop == 0 else round(1000 * r.v / r.pop, 2),
            }
        )
    totals = con.execute(
        "select year, sum(refugees_and_asylum_seekers) v from arcs where coo_iso = ? and year between ? and ? group by year order by year",
        [HERO_ORIGIN, y0 - 1, y1],
    ).df()
    # Sudan's share of the seven origins' rise in people abroad, 2010 to 2025 (the spoiler's number)
    rise = (
        con.execute(
            """
        select coo_iso, year, sum(refugees_and_asylum_seekers) v from arcs
        where year in (2010, ?) and coa_iso not in ('UNK', 'XXA') group by 1, 2
        """,
            [y1],
        )
        .df()
        .pivot(index="coo_iso", columns="year", values="v")
    )
    share = {
        "origin_rise": num(rise.loc[HERO_ORIGIN, y1] - rise.loc[HERO_ORIGIN, 2010]),
        "all_origins_rise": num(rise[y1].sum() - rise[2010].sum()),
    }
    share["share"] = round(share["origin_rise"] / share["all_origins_rise"], 3)
    hosts = {iso: pts[iso] for iso in sorted(keep) if iso in pts}
    hosts["TCD"]["featured"] = True
    return {
        "meta": {
            "origin": {"iso3": HERO_ORIGIN, **pts[HERO_ORIGIN]},
            "years": list(range(y0, y1 + 1)),
            "min_shown": HERO_MIN,
            "what": "Where people from Sudan were living at each year's end: year-end stocks, not flows or routes.",
            "sources": {"unhcr": UNHCR, "population": WB},
            "quirks": {
                "LBY": "Libya's Sudanese count jumped from 31,103 (2023) to 639,166 (2025); UNHCR's figures there read as registration catching up as much as arrivals."
            },
        },
        "hosts": hosts,
        "share_of_rise_2010": share,
        "totals": {int(r.year): num(r.v) for r in totals.itertuples()},
        "rows": rows,
    }


def countries() -> dict:
    g = gpd.read_parquet(GEO)
    lon0, lat0, lon1, lat1 = BBOX
    g = g[(g.lon >= lon0) & (g.lon <= lon1) & (g.lat >= lat0) & (g.lat <= lat1)].copy()
    g["geometry"] = g.geometry.simplify(SIMPLIFY_DEG, preserve_topology=True)
    feats = []
    for r in g.itertuples():
        geom = mapping(r.geometry)
        geom["coordinates"] = _round(geom["coordinates"])
        feats.append({"type": "Feature", "properties": {"iso3": r.iso3, "name": r.name}, "geometry": geom})
    return {
        "type": "FeatureCollection",
        "meta": {"source": NE, "simplify_deg": SIMPLIFY_DEG, "bbox": BBOX},
        "features": feats,
    }


def _round(coords, nd=2):
    if isinstance(coords, (int, float)):
        return round(coords, nd)
    return [_round(c, nd) for c in coords]


def hidden(con) -> dict:
    df = con.execute(
        """
        select iso3, year, abroad, idps_conflict_new, idps_disaster_new, idps_conflict_stock
        from internal_vs_abroad where year between 2021 and 2025 order by iso3, year
        """
    ).df()
    out = {}
    for iso, g in df.groupby("iso3"):
        g = g.sort_values("year")
        g["abroad_change"] = g.abroad.diff()
        out[iso] = {
            "name": name_of(iso),
            "rows": [
                {
                    "year": int(r.year),
                    "abroad": num(r.abroad),
                    "abroad_change": num(r.abroad_change),
                    "conflict_new": num(r.idps_conflict_new),
                    "disaster_new": num(r.idps_disaster_new),
                    "conflict_stock": num(r.idps_conflict_stock),
                }
                for r in g.itertuples()
                if r.year >= 2022
            ],
        }
    ratio = con.execute(
        """
        select iso3, median(idps_conflict_stock / nullif(abroad, 0)) m
        from internal_vs_abroad where year between 2010 and 2025 and abroad > 0 group by iso3
        """
    ).df()
    floods = [out[iso]["rows"] for iso in ("NER", "TCD", "NGA")]
    inside = sum(r["disaster_new"] for rows in floods for r in rows if r["year"] == 2024)
    abroad = sum(r["abroad_change"] for rows in floods for r in rows if r["year"] == 2024)
    return {
        "meta": {
            "what": "New internal displacements in a year (IDMC) beside the change in the country's people abroad (UNHCR) over the same year.",
            "floods_2024": {
                "inside": inside,
                "abroad_change": abroad,
                "inside_per_one_abroad": round(inside / abroad, 1),
            },
            "sources": {"idmc": IDMC, "unhcr": UNHCR},
            "idmc_derived": True,
            "quirks": {
                "BFA": "Burkina Faso's IDMC conflict stock is the same figure (2,062,534) for 2023 to 2025."
            },
        },
        "countries": out,
        "idps_per_person_abroad_median": {r.iso3: round(float(r.m), 1) for r in ratio.itertuples()},
    }


def burkina(con, pts) -> dict:
    hosts = ["MLI", "NER", "CIV", "TGO", "BEN", "GHA"]
    df = con.execute(
        "select year, coa_iso, refugees_and_asylum_seekers v from arcs where coo_iso = 'BFA' and year between 2021 and 2025 and coa_iso not in ('UNK','XXA')"
    ).df()
    rows = []
    for y, g in df.groupby("year"):
        byh = g.set_index("coa_iso").v
        total = int(g.v.sum())
        shown = {h: num(byh.get(h, 0)) for h in hosts}
        rows.append({"year": int(y), **shown, "other": total - sum(shown.values()), "total": total})
    side = con.execute(
        """
        select year, coo_iso, coa_iso, refugees_and_asylum_seekers v from arcs
        where ((coo_iso = 'MLI' and coa_iso = 'MRT') or (coo_iso = 'BFA' and coa_iso = 'MLI')) and year between 2021 and 2025
        order by coo_iso, year
        """
    ).df()
    return {
        "meta": {
            "what": "People from Burkina Faso (refugees and asylum-seekers) by host country at each year's end.",
            "hosts": {
                h: {"name": pts[h]["name"], "coastal": h in ("CIV", "TGO", "BEN", "GHA")} for h in hosts
            },
            "sources": {"unhcr": UNHCR},
        },
        "rows": rows,
        "sideways": [
            {"year": int(r.year), "coo": r.coo_iso, "coa": r.coa_iso, "v": num(r.v)}
            for r in side.itertuples()
        ],
    }


def lakechad(con, pts) -> dict:
    df = con.execute(
        """
        select year, coa_iso, refugees_and_asylum_seekers v from arcs
        where coo_iso = 'NGA' and coa_iso in ('NER', 'CMR', 'TCD') and year between 2014 and 2025 order by coa_iso, year
        """
    ).df()
    return {
        "meta": {
            "what": "Nigerians (refugees and asylum-seekers) living in Niger, Cameroon and Chad at each year's end.",
            "hosts": {h: pts[h]["name"] for h in ("NER", "CMR", "TCD")},
            "sources": {"unhcr": UNHCR},
        },
        "series": {
            h: [{"year": int(r.year), "v": num(r.v)} for r in g.itertuples()]
            for h, g in df.groupby("coa_iso")
        },
    }


def association(con) -> dict:
    df = con.execute(
        """
        select i.iso3, i.year, i.abroad, i.idps_conflict_new, i.idps_disaster_new, u.deaths_best
        from internal_vs_abroad i left join ucdp_country_year u on u.iso3 = i.iso3 and u.year = i.year
        where i.year between 2010 and 2025 order by i.iso3, i.year
        """
    ).df()
    df["abroad_change"] = df.groupby("iso3").abroad.diff()
    df = df[df.year >= 2011]
    measures = {
        "conflict_new": ("New conflict displacements (IDMC)", "idps_conflict_new"),
        "disaster_new": ("New disaster displacements (IDMC)", "idps_disaster_new"),
        "deaths": ("Battle-related deaths, best estimate (UCDP)", "deaths_best"),
    }
    results = {}
    for key, (label, col) in measures.items():
        r = stats.bootstrap_spearman(df[col], df["abroad_change"])
        results[key] = {
            "label": label,
            **{k: (num(v) if k in ("n", "n_boot") else round(v, 3)) for k, v in r.items()},
        }
    rows = [
        {
            "iso3": r.iso3,
            "year": int(r.year),
            "abroad_change": num(r.abroad_change),
            "conflict_new": num(r.idps_conflict_new),
            "disaster_new": num(r.idps_disaster_new),
            "deaths": num(r.deaths_best),
        }
        for r in df.itertuples()
    ]
    return {
        "meta": {
            "what": "Spearman rank correlation between each measure and the same country-year's change in people abroad; 95% percentile bootstrap interval over the country-years. An association, not a cause.",
            "countries": {iso: name_of(iso) for iso in ORIGINS},
            "years": [2011, 2025],
            "sources": {"idmc": IDMC, "ucdp": UCDP, "unhcr": UNHCR},
            "idmc_derived": True,
            "method": {
                "statistic": "Spearman rho",
                "interval": "95% percentile bootstrap",
                "n_boot": stats.DEFAULT_BOOT,
                "seed": stats.DEFAULT_SEED,
            },
        },
        "stats": results,
        "rows": rows,
    }


def timeline() -> dict:
    ev = pd.read_csv(EVENTS)
    return {
        "meta": {
            "what": "Dated events with a source each: context for the charts, never a cause.",
            "file": "data/timeline_events.csv",
        },
        "events": ev.to_dict(orient="records"),
    }


def returns(con) -> dict:
    ret = con.execute(
        "select year, returned_refugees v from unhcr_solutions where coo_iso = 'SSD' and coa_iso = 'SDN' and year between 2021 and 2025 order by year"
    ).df()
    stock = con.execute(
        "select year, refugees_and_asylum_seekers v from arcs where coo_iso = 'SDN' and coa_iso = 'SSD' and year between 2021 and 2025 order by year"
    ).df()
    return {
        "meta": {
            "what": "South Sudanese refugees who returned from Sudan in each year (UNHCR solutions) and Sudanese living in South Sudan at each year's end.",
            "sources": {"unhcr": UNHCR},
            "idmc_note": {
                "text": "The arrival of more than 256,000 people fleeing from abroad, particularly Sudan, and living in internal displacement in the country also increased pressures.",
                "source": "IDMC, GRID 2026, p. 16",
                "licence": IDMC["licence"],
            },
        },
        "returned_to_south_sudan": [{"year": int(r.year), "v": num(r.v)} for r in ret.itertuples()],
        "sudanese_in_south_sudan": [{"year": int(r.year), "v": num(r.v)} for r in stock.itertuples()],
    }


def main() -> None:
    con = duckdb.connect(str(DB), read_only=True)
    pts = points(con)
    write("arcs.json", arcs(con, pts))
    write("countries.json", countries())
    write("hidden.json", hidden(con))
    write("burkina.json", burkina(con, pts))
    write("lakechad.json", lakechad(con, pts))
    write("association.json", association(con))
    write("timeline.json", timeline())
    write("returns.json", returns(con))


if __name__ == "__main__":
    main()

import math

import pandas as pd
import pytest

from corridors import analysis as A


def arcs():
    rows = [
        # year, coo, coa, value
        (2012, "MLI", "MRT", 50),
        (2012, "MLI", "NER", 50),
        (2013, "MLI", "MRT", 60),
        (2013, "MLI", "CIV", 20),
        (2013, "BFA", "CIV", 20),
        (2013, "NGA", "NER", 30),
        (2014, "NGA", "NER", 30),
        (2014, "NGA", "CMR", 10),
    ]
    return pd.DataFrame(rows, columns=["year", "coo_iso", "coa_iso", "refugees_and_asylum_seekers"])


def test_share_hosted_in_coastal():
    out = A.share_hosted_in(arcs(), ["MLI", "BFA"], ["CIV"]).set_index("year")
    assert out.loc[2012, "share"] == 0
    assert out.loc[2013, "in_hosts"] == 40 and out.loc[2013, "total"] == 100
    assert out.loc[2013, "share"] == pytest.approx(0.4)


def test_corridor_series_has_one_column_per_host_in_order():
    out = A.corridor_series(arcs(), "NGA", ["NER", "CMR", "TCD"]).set_index("year")
    assert list(out.columns) == ["NER", "CMR", "TCD"]
    assert out.loc[2013].tolist() == [30, 0, 0]
    assert out.loc[2014].tolist() == [30, 10, 0]


def test_year_on_year_change_reads_absent_pairs_as_zero():
    ch = A.year_on_year_change(arcs()).set_index(["coo_iso", "coa_iso", "year"])
    assert ch.loc[("MLI", "MRT", 2013), "change"] == 10
    assert ch.loc[("MLI", "NER", 2013), "change"] == -50  # pair gone in 2013
    assert ch.loc[("MLI", "CIV", 2013), "change"] == 20  # pair new in 2013
    assert ("MLI", "MRT", 2012) not in ch.index  # no previous year for the first year


def test_rank_changes_largest_first():
    top = A.rank_changes(A.year_on_year_change(arcs()), n=2)
    assert top.loc[0, "change"] >= top.loc[1, "change"]
    assert (top.loc[0, "coo_iso"], top.loc[0, "coa_iso"]) == ("NGA", "NER")


def test_idps_per_refugee_handles_missing():
    internal = pd.DataFrame(
        {
            "iso3": ["MLI", "MLI", "BFA"],
            "crisis": ["Sahel"] * 3,
            "year": [2012, 2013, 2013],
            "abroad": [100, 0, 50],
            "idps_conflict_stock": [200.0, 300.0, None],
        }
    )
    out = A.idps_per_refugee(internal)
    assert out.loc[0, "idps_per_refugee"] == 2
    assert math.isnan(out.loc[1, "idps_per_refugee"]) and math.isnan(out.loc[2, "idps_per_refugee"])


def test_conflict_vs_disaster_shares_and_change():
    internal = pd.DataFrame(
        {
            "iso3": ["NER", "NER"],
            "crisis": ["Sahel"] * 2,
            "year": [2023, 2024],
            "abroad": [10, 30],
            "idps_conflict_stock": [1, 1],
            "idps_conflict_new": [100.0, 100.0],
            "idps_disaster_stock": [None, None],
            "idps_disaster_new": [None, 300.0],
        }
    )
    out = A.conflict_vs_disaster(internal)
    assert out.loc[0, "disaster_share_of_new"] == 0
    assert out.loc[1, "disaster_share_of_new"] == pytest.approx(0.75)
    assert math.isnan(out.loc[0, "abroad_change"]) and out.loc[1, "abroad_change"] == 20


def test_top_hosts_skips_missing_population():
    load = pd.DataFrame(
        {
            "year": [2024, 2024, 2024],
            "coa_iso": ["TCD", "MRT", "XXX"],
            "per_1000_all_origins": [60.0, 25.0, None],
        }
    )
    out = A.top_hosts(load, 2024, n=5)
    assert out["coa_iso"].tolist() == ["TCD", "MRT"]


def test_spearman_perfect_and_too_short():
    assert A.spearman(pd.Series([1, 2, 3, 4]), pd.Series([10, 20, 30, 40])) == pytest.approx(1.0)
    assert A.spearman(pd.Series([1, 2, 3, 4]), pd.Series([4, 3, 2, 1])) == pytest.approx(-1.0)
    assert math.isnan(A.spearman(pd.Series([1, 2]), pd.Series([1, 2])))

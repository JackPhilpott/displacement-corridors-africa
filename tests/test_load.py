import io
import zipfile

import pandas as pd

from corridors import load as L


def test_to_count_turns_dashes_into_zero():
    s = pd.Series(["-", "0", "12", ""])
    assert L.to_count(s).tolist() == [0, 0, 12, 0]


def test_read_unhcr_population_adds_combined_measure(tmp_path):
    p = tmp_path / "pop.csv"
    p.write_text(
        "year,coo_id,coo_name,coo,coo_iso,coa_id,coa_name,coa,coa_iso,refugees,asylum_seekers,"
        "returned_refugees,idps,returned_idps,stateless,ooc,oip,hst\n"
        "2023,177,Sudan,SUD,SDN,36,Chad,CHD,TCD,400000,12000,0,-,0,0,0,-,0\n",
        encoding="utf-8",
    )
    df = L.read_unhcr_population(p)
    assert df.loc[0, "coa_iso"] == "TCD" and df.loc[0, "refugees_and_asylum_seekers"] == 412000
    assert df.loc[0, "oip"] == 0 and df.loc[0, "idps"] == 0


def test_idmc_disasters_by_year_sums_events_and_keeps_missing_stock():
    ev = pd.DataFrame(
        {
            "iso3": ["NER", "NER", "TCD"],
            "country": ["Niger", "Niger", "Chad"],
            "year": [2024, 2024, 2024],
            "event_name": ["a", "b", "c"],
            "new_displacement": [100, 50, 10],
            "total_displacement": [None, None, 5.0],
        }
    )
    out = L.idmc_disasters_by_year(ev).set_index("iso3")
    assert out.loc["NER", "new_displacement"] == 150 and out.loc["NER", "events"] == 2
    assert pd.isna(out.loc["NER", "total_displacement"]) and out.loc["TCD", "total_displacement"] == 5


def test_read_worldbank_population_melts_the_wide_csv(tmp_path):
    csv = (
        '"Data Source","World Development Indicators",\n\n"Last Updated Date","2026-12-16",\n\n'
        '"Country Name","Country Code","Indicator Name","Indicator Code","2023","2024",\n'
        '"Chad","TCD","Population, total","SP.POP.TOTL","19000000","19800000",\n'
    )
    z = tmp_path / "wb.zip"
    with zipfile.ZipFile(z, "w") as zf:
        zf.writestr("API_SP.POP.TOTL_DS2_en_csv_v2_1.csv", "\ufeff" + csv)
        zf.writestr("Metadata_Country_API_x.csv", "x")
    df = L.read_worldbank_population(z)
    assert df.set_index("year").loc[2024, "population"] == 19800000 and set(df["iso3"]) == {"TCD"}


def test_read_ucdp_events_filters_and_maps_iso(tmp_path):
    header = (
        "id,year,type_of_violence,country,adm_1,latitude,longitude,date_start,deaths_civilians,best,extra\n"
    )
    rows = "1,2020,1,Mali,Gao,16.0,-0.1,2020-01-01,2,5,x\n2,2020,1,France,,48,2,2020-01-01,0,1,y\n"
    z = tmp_path / "ged.zip"
    with zipfile.ZipFile(z, "w") as zf:
        zf.writestr("GEDEvent_v26_1.csv", header + rows)
    df = L.read_ucdp_events(z)
    assert df["iso3"].tolist() == ["MLI"]
    agg = L.ucdp_country_year(df)
    assert agg.loc[0, "events"] == 1 and agg.loc[0, "deaths_best"] == 5


def test_views_sql_is_formattable():
    sql = L.VIEWS.format(year_from=2010, year_to=2025)
    assert "BETWEEN 2010 AND 2025" in sql
    buf = io.StringIO(sql)
    assert sum("CREATE VIEW" in line for line in buf) == 4

import pandas as pd

from corridors.checks import compare, round_like


def test_compare_finds_differences_and_ignores_all_zero_singletons():
    left = pd.DataFrame(
        {"year": [2020, 2020, 2021], "iso3": ["A", "B", "A"], "v": [10, 5, 7]},
    )
    right = pd.DataFrame(
        {"year": [2020, 2020, 2021, 2021], "iso3": ["A", "B", "B", "C"], "v": [10, 6, 0, 3]},
    )
    c = compare(left, right, ["year", "iso3"], ["v"], "t")
    assert c.compared == 2 and c.matched == 1
    # B 2020 differs; A 2021 exists only on the left with a non-zero value; C 2021 only on the right,
    # non-zero; B 2021 only on the right but zero, so not a mismatch.
    got = c.mismatches.set_index(["year", "iso3"])["_merge"].astype(str).to_dict()
    assert got == {(2020, "B"): "both", (2021, "A"): "left_only", (2021, "C"): "right_only"}
    assert c.only_left == 1 and c.only_right == 2


def test_round_like_uses_the_headline_precision():
    assert round_like(353_624, 354_000) == 354_000
    assert round_like(9_116_896, 9_100_000) == 9_100_000
    assert round_like(211, 210) == 210
    assert round_like(1_894, 1_900) == 1_900
    assert round_like(1_732_551, 1_733_000) == 1_733_000
    assert round_like(2_062_534, 2_100_000) == 2_100_000
    assert round_like(3_652_980, 3_500_000) == 3_700_000  # a real mismatch stays visible


def test_unhcr_printed_check_reads_every_measure(tmp_path):
    # the measures the hand-made file may name, each against a tiny raw extract
    from corridors.checks import unhcr_printed_check

    raw = tmp_path / "raw"
    (raw / "unhcr").mkdir(parents=True)
    (raw / "idmc").mkdir()
    pop = "year,coo_iso,coo_name,coa_iso,coa_name,refugees,asylum_seekers,returned_refugees,"
    pop += "oip,stateless,hst,ooc\n"
    pop += "2024,SDN,Sudan,TCD,Chad,1000,0,0,0,0,0,0\n2025,SDN,Sudan,TCD,Chad,1300,50,0,0,0,0,0\n"
    pop += "2025,SDN,Sudan,UNK,Unknown,900,0,0,0,0,0,0\n2025,SDN,Sudan,FRA,France,200,0,0,0,0,0,0\n"
    (raw / "unhcr" / "population_2010_2025.csv").write_text(pop, encoding="utf-8")
    sol = (
        "year,coo_iso,coo_name,coa_iso,coa_name,returned_refugees,resettlement,naturalisation,returned_idps\n"
    )
    sol += "2025,SDN,Sudan,EGY,Egypt,651,0,0,0\n"
    (raw / "unhcr" / "solutions_2010_2025.csv").write_text(sol, encoding="utf-8")
    head = "measure,year,headline,source,url,quote\n"
    head += "sudanese_refugees_world,2025,1500,s,u,q\nsudanese_refugees_world_change_pct,2025,50,s,u,q\n"
    head += "sudan_situation_refugees,2025,1300,s,u,q\nsudan_situation_asylum_seekers,2025,50,s,u,q\n"
    head += "sudan_situation_returned_refugees,2025,650,s,u,q\n"
    f = tmp_path / "printed.csv"
    f.write_text(head, encoding="utf-8")
    c, table = unhcr_printed_check(raw=raw, headlines=f)
    got = table.set_index("measure")["our_rounded"].to_dict()
    assert got["sudanese_refugees_world"] == 1500  # 1300 + 200, the unknown origin row excluded
    assert got["sudanese_refugees_world_change_pct"] == 50
    assert got["sudan_situation_refugees"] == 1300 and got["sudan_situation_asylum_seekers"] == 50
    assert got["sudan_situation_returned_refugees"] == 650  # 651 at the printed precision
    assert c.compared == 5 and c.matched == 5

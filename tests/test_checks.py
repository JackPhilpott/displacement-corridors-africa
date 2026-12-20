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

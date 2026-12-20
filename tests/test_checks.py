import pandas as pd

from corridors.checks import compare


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

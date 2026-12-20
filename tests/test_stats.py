import math

import numpy as np
import pytest

from corridors import stats as S


def test_spearman_perfect_monotone():
    x = [1, 2, 3, 4, 5]
    assert S.spearman(x, [10, 20, 30, 45, 100]) == pytest.approx(1.0)
    assert S.spearman(x, [5, 4, 3, 2, 1]) == pytest.approx(-1.0)


def test_spearman_ties_and_missing():
    assert S.spearman([1, 2, 2, 4], [1, 3, 3, 4]) == pytest.approx(1.0)
    assert math.isnan(S.spearman([1, 2], [2, 1]))
    assert math.isnan(S.spearman([1, 1, 1], [1, 2, 3]))
    assert S.spearman([1, 2, None, 4], [1, 2, 99, 4]) == pytest.approx(1.0)


def test_bootstrap_interval_brackets_rho_and_is_reproducible():
    rng = np.random.default_rng(1)
    x = rng.normal(size=60)
    y = x + rng.normal(scale=0.8, size=60)
    a = S.bootstrap_spearman(x, y, n_boot=300, seed=7)
    b = S.bootstrap_spearman(x, y, n_boot=300, seed=7)
    assert a == b
    assert a["n"] == 60 and a["n_boot"] == 300
    assert a["lo"] <= a["rho"] <= a["hi"]
    assert a["lo"] > 0  # a clear positive association keeps zero out of the interval


def test_bootstrap_interval_covers_zero_for_noise():
    rng = np.random.default_rng(2)
    x = rng.normal(size=80)
    y = rng.normal(size=80)
    r = S.bootstrap_spearman(x, y, n_boot=300, seed=3)
    assert r["lo"] < 0 < r["hi"]


def test_bootstrap_too_few_rows():
    r = S.bootstrap_spearman([1, 2], [2, 1], n_boot=10)
    assert r["n"] == 2 and all(math.isnan(r[k]) for k in ("rho", "lo", "hi"))

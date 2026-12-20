"""The one statistical layer (decision B16): a rank correlation with a bootstrap interval.

Every number here describes an association between two series of country-years. Nothing here
estimates a cause, and the page that shows these numbers says so.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

DEFAULT_BOOT = 2000
DEFAULT_SEED = 20261220


def _ranks(a: np.ndarray) -> np.ndarray:
    """Average ranks (ties share the mean rank), as Spearman's rho needs."""
    return pd.Series(a).rank(method="average").to_numpy()


def spearman(x, y) -> float:
    """Spearman rank correlation of two series, on the rows where both are present."""
    df = pd.DataFrame({"x": x, "y": y}).dropna()
    if len(df) < 3:
        return float("nan")
    rx, ry = _ranks(df["x"].to_numpy(float)), _ranks(df["y"].to_numpy(float))
    if rx.std() == 0 or ry.std() == 0:
        return float("nan")
    return float(np.corrcoef(rx, ry)[0, 1])


def bootstrap_spearman(
    x, y, n_boot: int = DEFAULT_BOOT, level: float = 0.95, seed: int = DEFAULT_SEED
) -> dict:
    """Spearman's rho with a percentile bootstrap interval over the paired rows.

    Rows (country-years) are resampled with replacement n_boot times; the interval is the
    percentile interval at the given level. Returns rho, lo, hi, n and n_boot. With fewer than
    three complete rows every value is NaN.
    """
    df = pd.DataFrame({"x": x, "y": y}).dropna()
    n = len(df)
    out = {"rho": float("nan"), "lo": float("nan"), "hi": float("nan"), "n": n, "n_boot": n_boot}
    if n < 3:
        return out
    xs, ys = df["x"].to_numpy(float), df["y"].to_numpy(float)
    out["rho"] = spearman(xs, ys)
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        r = spearman(xs[idx], ys[idx])
        if not np.isnan(r):
            draws.append(r)
    if draws:
        alpha = (1 - level) / 2
        out["lo"] = float(np.quantile(draws, alpha))
        out["hi"] = float(np.quantile(draws, 1 - alpha))
    return out

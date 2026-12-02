"""P2's equal-risk combination: a flat leg must not take over the weights."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
from falsify_universe import RISK_WINDOW, equal_risk  # noqa: E402

DAYS = RISK_WINDOW + 20


def two_legs(seed=0):
    idx = pd.date_range("2020-01-01", periods=DAYS, freq="B")
    rng = np.random.default_rng(seed)
    return pd.DataFrame({"a": rng.normal(0, 0.01, DAYS), "b": rng.normal(0, 0.02, DAYS)}, index=idx)


def test_a_leg_flat_for_the_whole_window_gets_no_weight():
    rets = two_legs().assign(b=0.0)  # a strategy sleeve out of the market
    combo = equal_risk(rets, rets)
    # The old 1/vol gave the flat leg an infinite weight and the combination 0.
    assert (combo != 0).all()
    assert combo.iloc[-1] == pytest.approx(rets["a"].iloc[-1])


def test_weights_come_from_risk_so_two_variants_share_them():
    asset = two_legs()
    static = asset * 0.5
    combo_asset = equal_risk(asset, asset)
    combo_static = equal_risk(static, asset)
    assert combo_static.to_numpy() == pytest.approx(0.5 * combo_asset.to_numpy())
    assert len(combo_asset) == DAYS - RISK_WINDOW  # weights known a day ahead

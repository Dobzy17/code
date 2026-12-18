import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parents[1]))
from data import patch_last_close


def _s():
    return pd.Series([100.0, 101.0], index=pd.to_datetime(["2026-12-15", "2026-12-16"]))


def test_newer_fallback_close_is_appended():
    s, used = patch_last_close(_s(), "ACWI", fetch_close=lambda t: ("2026-12-17", 102.5))
    assert used and s.index[-1] == pd.Timestamp("2026-12-17") and s.iloc[-1] == 102.5


def test_same_day_none_or_invalid_is_ignored():
    for got in (("2026-12-16", 99.0), None, ("2026-12-17", 0.0)):
        s, used = patch_last_close(_s(), "ACWI", fetch_close=lambda t, g=got: g)
        assert not used and len(s) == 2

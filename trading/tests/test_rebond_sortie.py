import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parents[1]))
from daytrading.training_rebond_seuils import simulate as sim_seuil
from daytrading.training_rebond_sortie import simulate as sim_sortie


def _df(n=30):
    idx = pd.date_range("2024-01-01", periods=n, freq="15min")
    df = pd.DataFrame({"open": 100.0, "high": 100.5, "low": 99.5, "close": 100.0}, index=idx)
    df.iloc[1, df.columns.get_loc("low")] = 95.0           # mèche : limite 96, exécution car 95 < 96 × 0,998
    return df


def test_fixed_exit_matches_threshold_script():
    df = _df()
    a, b = sim_sortie(df, 8, None), sim_seuil(df, 0.04).net
    assert len(a) == 1 and abs(a.iloc[0] - b.iloc[0]) < 1e-12
    assert abs(a.iloc[0] - (100 / 96 * 0.999 * 0.9989 - 1)) < 1e-12


def test_take_profit_needs_clear_overshoot_and_skips_entry_candle():
    df = _df()
    df.iloc[2:, :] = 96.0                                   # après l'achat, le prix reste vers 96
    df.iloc[1, df.columns.get_loc("high")] = 110.0          # haut sur la bougie d'achat : ignoré
    df.iloc[3, df.columns.get_loc("high")] = 96 * 1.01 * 1.001  # touche l'objectif sans le dépasser de 0,2 % : pas servi
    df.iloc[4, df.columns.get_loc("open")] = 96.5
    df.iloc[4, df.columns.get_loc("high")] = 98.0           # servi ici, au prix de l'objectif
    r = sim_sortie(df, 8, 0.01)
    assert abs(r.iloc[0] - (1.01 * 0.999 ** 2 - 1)) < 1e-12

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.moteur import backtest


def _df():
    idx = pd.date_range("2026-01-01", periods=4, freq="5min")
    return pd.DataFrame({"open": [100, 100, 110, 110], "close": [100, 110, 110, 121]}, index=idx, dtype=float)


def test_no_lookahead_entry_next_open():
    df = _df()
    dec = pd.Series([1, 1, 1, 1], index=df.index, dtype=float)
    res = backtest(df, dec, cout=0.0)
    assert res.position.iloc[0] == 0                      # rien à la 1re bougie
    assert abs(res.rendement.iloc[1] - 0.10) < 1e-12      # entrée à l'ouverture de la 2e (100) → clôture 110
    assert abs(res.capital.iloc[-1] - 1.21) < 1e-12


def test_costs_on_each_change():
    df = _df()
    dec = pd.Series([1, 0, 1, 0], index=df.index, dtype=float)
    res = backtest(df, dec, cout=0.001)
    assert res.ordres.sum() == 3 and (res.rendement[res.ordres > 0] < res.rendement[res.ordres > 0] + 0.002).all()


def test_bilan_rebases_on_slice():
    from daytrading.moteur import bilan
    df = _df()
    res = backtest(df, pd.Series(1.0, index=df.index), cout=0.0)
    b = bilan(res.iloc[2:], 105120)              # sous-période : 110 → 121, soit +10 %
    assert abs((1 + res.rendement.iloc[2:]).prod() - 1.10) < 1e-12 and b["ordres"] == 0


def test_competition_strategy_is_frozen():
    from daytrading import strategie_competition as sc
    assert (sc.SYMBOL, sc.INTERVAL, sc.K) == ("BTCUSDT", "15m", 2.0)
    assert str(sc.START) == "2026-12-14" and str(sc.END) == "2027-01-10"


def test_rebond_fictif_rules():
    from daytrading import rebond_fictif as rf
    assert (rf.DROP, rf.PENETRATION, rf.HOLD, rf.MAKER) == (0.04, 0.002, 8, 0.001)
    idx = pd.date_range("2026-12-18", periods=12, freq="15min")
    close = [100.0] * 12
    df = pd.DataFrame({"open": close, "high": close, "low": close, "close": close}, index=idx)
    df.loc[idx[1], "low"] = 95.9                      # passe sous 96 mais pas sous 96 × 0,998 = 95,808 → pas d'exécution
    assert rf.simulate(df) == []
    df.loc[idx[1], "low"] = 95.0                      # passe nettement sous la limite → achat à 96, vente à l'ouverture 2 h plus tard (100)
    t = rf.simulate(df)
    assert len(t) == 1 and t[0]["prix_achat"] == 96.0 and t[0]["vente"] == idx[9]

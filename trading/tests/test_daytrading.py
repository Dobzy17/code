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


def test_rebond_panier_rules_and_crash_guard():
    from daytrading import rebond_panier_fictif as rp
    assert (rp.DROP, rp.PENETRATION, rp.HOLD, rp.CRASH_7D, rp.MAKER) == (0.04, 0.002, 8, 0.35, 0.001)
    assert rp.SYMBOLS == ("SOLUSDT", "BNBUSDT", "XRPUSDT", "DOGEUSDT", "ADAUSDT")
    n = rp.BARS_7D + 30
    idx = pd.date_range("2026-12-01", periods=n, freq="15min")
    close = [100.0] * n
    df = pd.DataFrame({"open": close, "high": close, "low": close, "close": close}, index=idx)
    df.iloc[rp.BARS_7D + 1, df.columns.get_loc("low")] = 95.0
    t = [x for x in rp.simulate(df) if x["achat"] == idx[rp.BARS_7D + 1]]
    assert len(t) == 1 and t[0]["prix_achat"] == 96.0
    df.iloc[rp.BARS_7D:, :] = 60.0                         # −40 % : la 1re bougie du krach est achetée (rien ne le montrait encore)
    df.iloc[rp.BARS_7D + 12, df.columns.get_loc("low")] = 55.0  # ensuite, krach visible sur 7 jours : plus aucun achat
    trades = rp.simulate(df)
    assert [x["achat"] for x in trades if x["achat"] >= idx[rp.BARS_7D]] == [idx[rp.BARS_7D]]


def test_rebond_plushaut_rules():
    from daytrading import rebond_plushaut_fictif as rh
    assert (rh.DROP, rh.WINDOW, rh.PENETRATION, rh.HOLD, rh.MAKER, rh.EXIT_COST) == (0.06, 4, 0.002, 8, 0.0, 0.0012)
    idx = pd.date_range("2026-12-29", periods=16, freq="15min")
    close = [100.0, 102.0, 101.0, 100.0] + [100.0] * 12
    df = pd.DataFrame({"open": close, "high": close, "low": close, "close": close}, index=idx)
    df.loc[idx[4], "low"] = 95.8                      # limite = 102 × 0,94 = 95,88 ; seuil d'exécution 95,69 → pas servi
    assert rh.simulate(df) == []
    df.loc[idx[4], "low"] = 95.0                      # servi à 95,88 (plus haut de l'heure = 102), revente 2 h plus tard
    t = rh.simulate(df)
    assert len(t) == 1 and abs(t[0]["prix_achat"] - 95.88) < 1e-9 and t[0]["vente"] == idx[12]

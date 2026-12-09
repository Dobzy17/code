"""Crypto : pire scénario de la règle (SMA150 ±3 %) — un marché sans tendance pendant 2 ans.
(1) Historique : pire rendement de la règle sur 2 ans glissants depuis 2018 (BTC+ETH 50/50).
(2) Simulation : 2 000 marchés « en dents de scie » de 2 ans (marche aléatoire SANS tendance, volatilité réelle de BTC de 60 %/an),
    perte de la règle vs garder. Frais 0,25 %.
Usage : python3 trading/training_whipsaw_worst.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import pandas as pd

import backtest as bt
import strategies as st
from data import clean_spikes, load_prices
from research import daily

rng = np.random.default_rng(7)


def main():
    raw, _ = clean_spikes(load_prices(["BTC-USD", "ETH-USD"], start="2014-01-01"))
    p = daily(raw).loc["2017-11-09":].dropna()
    eq = bt.run(p, st.trend_band(p, 150, 0.03), cost_bps=25)["2018-07-01":]
    r2 = eq / eq.shift(730) - 1
    worst_end = r2.idxmin()
    bh = bt.run(p, st.buy_hold(p), cost_bps=25)["2018-07-01":]
    md = ["# Pire scénario : un marché sans tendance pendant 2 ans", "",
          "## 1. Historique (BTC+ETH avec la règle, 2 ans glissants depuis 2018)", "",
          f"- Pire période de 2 ans : **{r2.min():+.0%}** (jusqu'au {worst_end.date()}) ; sur la même période, garder BTC+ETH : "
          f"{bh[worst_end] / bh.shift(730)[worst_end] - 1:+.0%}.",
          f"- Part des périodes de 2 ans où la règle perd de l'argent : {(r2.dropna() < 0).mean():.0%}.", "",
          "## 2. Simulation : 2 000 marchés sans tendance de 2 ans (volatilité 60 %/an)", ""]
    n, days, vol = 2000, 730 + 150, 0.60 / np.sqrt(365)
    rule_ret, hold_ret, flips = [], [], []
    for _ in range(n):
        r = rng.normal(-0.5 * vol ** 2, vol, days)                   # espérance de prix nulle (pas de tendance)
        s = pd.Series(100 * np.exp(np.cumsum(r)), index=pd.date_range("2000-01-01", periods=days))
        w = st.trend_band(s.to_frame("X"), 150, 0.03)
        e = bt.run(s.to_frame("X"), w, cost_bps=25).iloc[150:]
        rule_ret.append(e.iloc[-1] / e.iloc[0] - 1)
        hold_ret.append(s.iloc[-1] / s.iloc[150] - 1)
        flips.append(int((w["X"].iloc[150:].diff().abs() > 0).sum()))
    rr, hr = np.array(rule_ret), np.array(hold_ret)
    md += ["| | Médiane | 10 % pires | 5 % pires | Pire cas |", "|---|---|---|---|---|",
           f"| Règle de tendance | {np.median(rr):+.0%} | {np.percentile(rr, 10):+.0%} | {np.percentile(rr, 5):+.0%} | {rr.min():+.0%} |",
           f"| Garder | {np.median(hr):+.0%} | {np.percentile(hr, 10):+.0%} | {np.percentile(hr, 5):+.0%} | {hr.min():+.0%} |",
           "", f"Changements de position médians sur 2 ans : {int(np.median(flips))} (soit {int(np.median(flips)) // 2} allers-retours).",
           "Sur le portefeuille complet (30 % en crypto), multiplier ces pertes par 0,3."]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_whipsaw_worst_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

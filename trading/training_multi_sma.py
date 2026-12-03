"""Crypto : remplacer la moyenne 150 j unique par un « vote » de 4 durées (50, 100, 150, 200 j, chacune avec ±3 %) :
exposition = part des durées haussières. Moins dépendant d'un seul réglage : est-ce au moins aussi rentable ?
Usage : python3 trading/training_multi_sma.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pandas as pd

import backtest as bt
import strategies as st
from data import clean_spikes, load_prices
from research import daily


def main():
    raw, _ = clean_spikes(load_prices(["ACWI", "BTC-USD", "ETH-USD"], start="2014-01-01"))
    p = daily(raw).loc["2017-11-09":].dropna()
    c = p[["BTC-USD", "ETH-USD"]]
    rules = {"SMA150 ±3 % (robot actuel)": st.trend_band(c, 150, 0.03),
             "Vote 50/100/150/200 j": sum(st.trend_band(c, w, 0.03) for w in (50, 100, 150, 200)) / 4,
             "Vote 100/150/200 j": sum(st.trend_band(c, w, 0.03) for w in (100, 150, 200)) / 3,
             "Donchian ensemble (leçon 3)": st.donchian_ensemble(c)}
    md = ["# Une durée ou plusieurs durées combinées ? (portefeuille complet 70 % ACWI + 30 % crypto)", "",
          "| Règle | 2018-07 → 2020 | 2021+ | Perte max 2021+ | Sharpe 2021+ | Ordres crypto |", "|---|---|---|---|---|---|"]
    for name, w in rules.items():
        ww = w * 0.30
        ww["ACWI"] = 0.70
        eq = bt.run(p, ww[p.columns])
        a, b = eq["2018-07-01":"2020-12-31"], eq["2021-01-01":]
        ma, mb = bt.metrics(a / a.iloc[0]), bt.metrics(b / b.iloc[0])
        n = int((w.diff().abs() > 1e-9).sum().sum())
        md.append(f"| {name} | {ma['rendement_annuel']:+.1%} | {mb['rendement_annuel']:+.1%} | {mb['perte_max']:.0%} | {mb['sharpe']:.2f} | {n} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_multi_sma_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

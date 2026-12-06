"""Crypto : choisir entre BTC et ETH selon leur force relative (ratio ETH/BTC au-dessus de sa moyenne 90 j → ETH, sinon BTC),
à l'intérieur de la règle de tendance, contre le 50/50 actuel. Frais 0,25 %.
Usage : python3 trading/training_btc_vs_eth.py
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
    raw, _ = clean_spikes(load_prices(["BTC-USD", "ETH-USD"], start="2014-01-01"))
    p = daily(raw).loc["2017-11-09":].dropna()
    on = st.trend_band(p, 150, 0.03) > 0
    ratio = p["ETH-USD"] / p["BTC-USD"]
    md = ["# BTC ou ETH selon leur force relative ?", "", "| Méthode | 2018-07 → 2020 | 2021+ | Perte max | Ordres |", "|---|---|---|---|---|"]
    variants = {"50/50 avec tendance (actuel)": st.trend_band(p, 150, 0.03)}
    for win in (60, 90, 180):
        eth_strong = ratio > ratio.rolling(win).mean()
        w = pd.DataFrame({"BTC-USD": on["BTC-USD"] & ~eth_strong, "ETH-USD": on["ETH-USD"] & eth_strong}).astype(float)
        # si l'actif choisi n'est pas en tendance, on reste en cash (pas de report sur l'autre)
        variants[f"Le plus fort sur {win} j (avec tendance)"] = w
    for name, w in variants.items():
        eq = bt.run(p, w, cost_bps=25)
        a, b, f = eq["2018-07-01":"2020-12-31"], eq["2021-01-01":], eq["2018-07-01":]
        ma, mb, mf = bt.metrics(a / a.iloc[0]), bt.metrics(b / b.iloc[0]), bt.metrics(f / f.iloc[0])
        md.append(f"| {name} | {ma['rendement_annuel']:+.1%} | {mb['rendement_annuel']:+.1%} | {mf['perte_max']:.0%} | {int((w.diff().abs() > 0).sum().sum())} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_btc_vs_eth_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

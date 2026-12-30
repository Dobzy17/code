"""Crypto : ajouter des « altcoins » au satellite BTC+ETH, choisis SANS le recul (paniers des ~20 premières cryptos
début 2018 et début 2021, leçon 8), avec la meilleure règle pour les altcoins (cassures Donchian, leçon 11).
Satellite testé : BTC/ETH avec la règle du robot (SMA150 ±3 %), plus 0 %, 10 % ou 20 % d'altcoins (Donchian).
Usage : python3 trading/training_altcoins.py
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
from training_survivor import UNIVERSES


def main():
    md = ["# Ajouter des altcoins (choisis à l'époque) au satellite BTC+ETH", "",
          "| Départ | Part d'altcoins | Rendement/an | Perte max | Sharpe | ×capital |", "|---|---|---|---|---|---|"]
    for name, (start, tickers) in UNIVERSES.items():
        raw = load_prices(tickers, start="2017-01-01")
        p, _ = clean_spikes(daily(raw).loc[str(int(start[:4]) - 1) + "-01-01":])
        core = p[["BTC-USD", "ETH-USD"]]
        alts = p[[t for t in tickers if t not in ("BTC-USD", "ETH-USD")]]
        w_core = st.trend_band(core, 150, 0.03)
        w_alt = st.donchian_ensemble(alts)
        for share in (0.0, 0.10, 0.20):
            w = pd.concat([w_core * (1 - share), w_alt * share], axis=1)[p.columns].fillna(0.0)
            eq = bt.run(p.fillna(0), w).loc[start:]
            m = bt.metrics(eq / eq.iloc[0])
            md.append(f"| {name} | {share:.0%} | {m['rendement_annuel']:+.1%} | {m['perte_max']:.0%} | {m['sharpe']:.2f} | ×{m['multiplicateur']:.2f} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_altcoins_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

"""Autres marchés : en régime d'inflation forte (≥ 4 %, connue avec 1 mois de retard), la règle de tendance
(moyenne 150 séances ±3 %) protège-t-elle mieux que l'achat-conservation ? Cash rémunéré (^IRX). 2006-2026.
Seuls épisodes : 2008 et 2021-2023 → résultat à prendre avec précaution.
Usage : python3 trading/training_inflation_trend.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pandas as pd

import strategies as st
from data import load_prices
from training_curve import fred

ASSETS = {"SPY": "Actions US", "GLD": "Or", "DBC": "Matières premières", "IEF": "Obligations d'État", "VNQ": "Immobilier coté"}


def main():
    cpi = fred("CPIAUCSL")
    infl = (cpi / cpi.shift(12) - 1)
    infl.index = infl.index + pd.DateOffset(months=1, days=14)      # publication environ 2 semaines après le mois suivant
    px = load_prices(list(ASSETS), start="2005-01-01").dropna()
    rf = load_prices(["^IRX"], start="2005-01-01")["^IRX"].reindex(px.index).ffill().fillna(0) / 100 / 252
    high = infl.reindex(px.index, method="ffill") >= 0.04
    r = px.pct_change().fillna(0)
    md = ["# Inflation forte : achat-conservation ou règle de tendance ?", "",
          f"Jours en régime d'inflation forte (connue) : {int(high.sum())} sur {len(high)} ({high.mean():.0%}), 2006-2026.", "",
          "| Actif | Achat-conservation : rendement annualisé pendant l'inflation forte | Tendance | Achat-conservation le reste du temps | Tendance le reste du temps |",
          "|---|---|---|---|---|"]
    for t, lab in ASSETS.items():
        inv = st.trend_band(px[[t]], 150, 0.03)[t].shift(1).fillna(0)
        cost = inv.diff().abs().fillna(0) * 0.002
        r_tr = inv * r[t] + (1 - inv) * rf - cost
        def ann(x, m):
            x = x[m]
            return (1 + x).prod() ** (252 / max(len(x), 1)) - 1
        md.append(f"| {lab} | {ann(r[t], high):+.1%} | {ann(r_tr, high):+.1%} | {ann(r[t], ~high):+.1%} | {ann(r_tr, ~high):+.1%} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_inflation_trend_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

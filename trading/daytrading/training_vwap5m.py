"""Day trading — exercice : retour au VWAP en bougies de 5 min (BTC, 2022-2026) au lieu de 15 min. Plus d'occasions, ou plus de faux signaux ?
Réglage 2022-2023, jugement 2024-2026 (les bougies de 5 min ne sont téléchargées que depuis 2022). Frais 0,11 % par ordre.
Usage : python3 trading/daytrading/training_vwap5m.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import numpy as np
import pandas as pd

from daytrading.donnees import bougies
from daytrading.moteur import backtest, bilan


def vwap_decisions_n(df: pd.DataFrame, k: float, bars_per_day: int) -> pd.Series:
    day = df.index.normalize()
    tp = (df.high + df.low + df.close) / 3
    vwap = (tp * df.volume).groupby(day).cumsum() / df.volume.groupby(day).cumsum()
    n_in_day = df.groupby(day).cumcount() + 1
    sigma = df.close.pct_change().rolling(bars_per_day * 4).std() * np.sqrt(n_in_day) * vwap
    dev = (df.close - vwap) / sigma
    last_bar = df.index.to_series().groupby(day).transform("max") == df.index.to_series()
    dec, pos = np.zeros(len(df)), 0.0
    for i, (dv, lb) in enumerate(zip(dev.values, last_bar.values)):
        if pos == 0 and dv <= -k and not lb:
            pos = 1.0
        elif pos == 1 and (dv >= 0 or lb):
            pos = 0.0
        dec[i] = pos
    return pd.Series(dec, index=df.index)


def main():
    md = ["# Retour au VWAP : 5 min contre 15 min (BTC, frais 0,11 %)", "",
          "| Bougies | k | 2022-2023 /an | 2024-2026 /an | Perte max 2024+ | Trades/semaine 2024+ |", "|---|---|---|---|---|---|"]
    for interval, bpd, per in (("15m", 96, 35040), ("5m", 288, 105120)):
        df = bougies("BTCUSDT", interval, "2022-01-01", "2026-12-13")
        for k in (1.75, 2.0, 2.25, 2.5):
            r = backtest(df, vwap_decisions_n(df, k, bpd))
            a, b = bilan(r[:"2023"], per), bilan(r["2024":], per)
            weeks = (r["2024":].index[-1] - r["2024":].index[0]).days / 7
            md.append(f"| {interval} | {k} | {a['rendement_annuel']:+.1%} | {b['rendement_annuel']:+.1%} | {b['perte_max']:.0%} | {b['ordres'] / 2 / weeks:.2f} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_vwap5m_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

"""Day trading — exercice 3 : retour à la moyenne intraday. Sur BTC en 15 min : acheter quand la clôture tombe à k écarts-types sous
le prix moyen pondéré par les volumes de la journée (VWAP, journée UTC) ; revendre au retour au VWAP ou en fin de journée.
k = 1,5 / 2 / 2,5 / 3. Écart-type = volatilité des rendements de 15 min sur les 4 derniers jours, ramenée à l'écart depuis le début de journée.
Réglage 2018-2023, jugement 2024-2026. Frais 0,11 % par ordre.
Usage : python3 trading/daytrading/training_vwap.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import numpy as np
import pandas as pd

from daytrading.donnees import bougies
from daytrading.moteur import backtest, bilan


def vwap_decisions(df: pd.DataFrame, k: float) -> pd.Series:
    day = df.index.normalize()
    tp = (df.high + df.low + df.close) / 3
    vwap = (tp * df.volume).groupby(day).cumsum() / df.volume.groupby(day).cumsum()
    n_in_day = df.groupby(day).cumcount() + 1
    sigma = df.close.pct_change().rolling(96 * 4).std() * np.sqrt(n_in_day) * vwap
    dev = (df.close - vwap) / sigma
    last_bar = df.index.to_series().groupby(day).transform("max") == df.index.to_series()
    dec = np.zeros(len(df))
    pos = 0.0
    for i, (dv, lb) in enumerate(zip(dev.values, last_bar.values)):
        if pos == 0 and dv <= -k and not lb:
            pos = 1.0
        elif pos == 1 and (dv >= 0 or lb):
            pos = 0.0
        dec[i] = pos
    return pd.Series(dec, index=df.index)


def main():
    df = bougies("BTCUSDT", "15m", "2018-01-01", "2026-12-11")
    md = ["# Day trading — retour à la moyenne de la journée (VWAP) sur BTC", "",
          "| k (écarts-types) | 2018-2023 avant frais | 2018-2023 après frais | 2024-2026 avant frais | 2024-2026 après frais | Perte max 2024+ | Ordres 2024+ |",
          "|---|---|---|---|---|---|---|"]
    for k in (1.5, 2.0, 2.5, 3.0):
        d = vwap_decisions(df, k)
        g, n = backtest(df, d, cout=0.0), backtest(df, d)
        ga, gb, na, nb = bilan(g[:"2023"], 35040), bilan(g["2024":], 35040), bilan(n[:"2023"], 35040), bilan(n["2024":], 35040)
        md.append(f"| {k} | {ga['rendement_annuel']:+.1%} | {na['rendement_annuel']:+.1%} | {gb['rendement_annuel']:+.1%} | {nb['rendement_annuel']:+.1%} | "
                  f"{nb['perte_max']:.0%} | {nb['ordres']} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_vwap_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

"""Day trading — exercice : rebond après une chute brutale (cascade de liquidations). Si une bougie de 15 min fait −x % ou pire,
acheter à l'ouverture suivante et revendre H heures plus tard. x = 2 / 3 / 4 %, H = 1 / 2 / 4 h. Frais 0,11 % par ordre.
Réglage 2018-2023, jugement 2024-2026, BTC et ETH.
Usage : python3 trading/daytrading/training_rebond.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import numpy as np
import pandas as pd

from daytrading.donnees import bougies
from daytrading.moteur import backtest, bilan


def rebound_decisions(df: pd.DataFrame, drop: float, hold_bars: int) -> pd.Series:
    r = df.close / df.open - 1
    sig = (r <= -drop).values
    dec, left = np.zeros(len(df)), 0
    for i in range(len(df)):
        if sig[i] and left == 0:
            left = hold_bars
        dec[i] = 1.0 if left > 0 else 0.0
        if left > 0:
            left -= 1
    return pd.Series(dec, index=df.index)


def main():
    md = ["# Rebond après une chute brutale (bougie de 15 min), frais 0,11 %", "",
          "| Actif | Chute | Durée | 2018-2023 /an | 2024-2026 /an | Perte max 2024+ | Trades 2024+ | Gain moyen par trade 2024+ (avant frais) |",
          "|---|---|---|---|---|---|---|---|"]
    for sym in ("BTCUSDT", "ETHUSDT"):
        df = bougies(sym, "15m", "2018-01-01", "2026-12-13")
        for drop in (0.02, 0.03, 0.04):
            for h in (4, 8, 16):
                d = rebound_decisions(df, drop, h)
                r, g = backtest(df, d), backtest(df, d, cout=0.0)
                a, b = bilan(r[:"2023"], 35040), bilan(r["2024":], 35040)
                trades = b["ordres"] / 2
                gross = (1 + g["2024":].rendement).prod() - 1
                per_trade = (1 + gross) ** (1 / trades) - 1 if trades else float("nan")
                md.append(f"| {sym[:3]} | −{drop:.0%} | {h // 4} h | {a['rendement_annuel']:+.1%} | {b['rendement_annuel']:+.1%} | {b['perte_max']:.0%} | "
                          f"{trades:.0f} | {per_trade:+.2%} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

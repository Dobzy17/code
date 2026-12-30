"""Day trading — exercice : cassure de volatilité (Larry Williams). Chaque jour UTC : seuil = ouverture du jour + x × amplitude (haut − bas) de la veille.
Achat à l'ouverture de la bougie suivant la première clôture de 15 min au-dessus du seuil ; revente à la fin de la journée. x = 0,3 / 0,5 / 0,7.
Frais 0,11 % par ordre. Réglage 2018-2023, jugement 2024-2026.
Usage : python3 trading/daytrading/training_williams.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import numpy as np
import pandas as pd

from daytrading.donnees import bougies
from daytrading.moteur import backtest, bilan


def williams_decisions(df: pd.DataFrame, x: float) -> pd.Series:
    day = df.index.normalize()
    d = df.groupby(day).agg(open=("open", "first"), high=("high", "max"), low=("low", "min"))
    thr = (d.open + x * (d.high - d.low).shift(1)).reindex(day).values
    last_bar = (df.index.to_series().groupby(day).transform("max") == df.index.to_series()).values
    dec, pos, cur = np.zeros(len(df)), 0.0, None
    for i, (c, t, lb, dd) in enumerate(zip(df.close.values, thr, last_bar, day)):
        if dd != cur:
            cur, used = dd, False
        if pos == 0 and not used and not np.isnan(t) and c > t and not lb:
            pos, used = 1.0, True
        if lb:
            pos = 0.0
        dec[i] = pos
    return pd.Series(dec, index=df.index)


def main():
    md = ["# Cassure de volatilité (Larry Williams), frais 0,11 %", "",
          "| Actif | x | 2018-2023 /an | 2024-2026 /an | Perte max 2024+ | Trades 2024+ | 2024-2026 avant frais |", "|---|---|---|---|---|---|---|"]
    for sym in ("BTCUSDT", "ETHUSDT"):
        df = bougies(sym, "15m", "2018-01-01", "2026-12-13")
        for x in (0.3, 0.5, 0.7):
            d = williams_decisions(df, x)
            r, g = backtest(df, d), backtest(df, d, cout=0.0)
            a, b, gb = bilan(r[:"2023"], 35040), bilan(r["2024":], 35040), bilan(g["2024":], 35040)
            md.append(f"| {sym[:3]} | {x} | {a['rendement_annuel']:+.1%} | {b['rendement_annuel']:+.1%} | {b['perte_max']:.0%} | {b['ordres'] / 2:.0f} | "
                      f"{gb['rendement_annuel']:+.1%} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_williams_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

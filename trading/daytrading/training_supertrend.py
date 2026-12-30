"""Day trading — exercice : Supertrend (indicateur très répandu sur TradingView ; aussi dans le dépôt freqtrade-strategies, avec des réglages
optimisés sur le passé). Version standard : ATR sur N bougies, multiplicateur m ; achat quand le Supertrend passe en tendance haussière,
vente quand il repasse baissier (achat seulement). Bougies de 1 h (agrégées depuis le 15 min), BTC et ETH, réglage 2018-2023, jugement 2024-2026,
réglages (N, m) = (10, 2), (10, 3), (14, 3), (20, 4) pour juger la robustesse. Frais 0,11 % par ordre.
Usage : python3 trading/daytrading/training_supertrend.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import numpy as np
import pandas as pd

from daytrading.donnees import bougies
from daytrading.moteur import backtest, bilan


def supertrend_dir(df: pd.DataFrame, n: int, m: float) -> pd.Series:
    h, l, c = df.high.values, df.low.values, df.close.values
    tr = np.maximum.reduce([h - l, np.abs(h - np.roll(c, 1)), np.abs(l - np.roll(c, 1))])
    tr[0] = h[0] - l[0]
    atr = pd.Series(tr).ewm(alpha=1 / n, adjust=False).mean().values
    mid = (h + l) / 2
    ub, lb = mid + m * atr, mid - m * atr
    fub, flb, up = ub.copy(), lb.copy(), np.ones(len(c), dtype=bool)
    for i in range(1, len(c)):
        fub[i] = ub[i] if (ub[i] < fub[i - 1] or c[i - 1] > fub[i - 1]) else fub[i - 1]
        flb[i] = lb[i] if (lb[i] > flb[i - 1] or c[i - 1] < flb[i - 1]) else flb[i - 1]
        if up[i - 1]:
            up[i] = not (c[i] < flb[i])
        else:
            up[i] = c[i] > fub[i]
    return pd.Series(up.astype(float), index=df.index)


def main():
    md = ["# Supertrend en 1 h (achat seulement, frais 0,11 %)", "",
          "| Actif | (N, m) | 2018-2023 /an | 2024-2026 /an | Perte max 2024+ | Trades/an 2024+ | BTC/ETH gardé 2024-2026 /an |", "|---|---|---|---|---|---|---|"]
    for sym in ("BTCUSDT", "ETHUSDT"):
        m15 = bougies(sym, "15m", "2018-01-01", "2026-12-15")
        df = m15.resample("1h").agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}).dropna()
        bh = bilan(backtest(df, pd.Series(1.0, index=df.index))["2024":], 8760)
        for n, mm in ((10, 2), (10, 3), (14, 3), (20, 4)):
            r = backtest(df, supertrend_dir(df, n, mm))
            a, b = bilan(r[:"2023"], 8760), bilan(r["2024":], 8760)
            md.append(f"| {sym[:3]} | ({n}, {mm}) | {a['rendement_annuel']:+.1%} | {b['rendement_annuel']:+.1%} | {b['perte_max']:.0%} | {b['ordres'] / 2 / 2.96:.0f} | "
                      f"{bh['rendement_annuel']:+.1%} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_supertrend_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

"""Day trading — exercice : rejouer une stratégie open source populaire de la communauté freqtrade (« Strategy001 », dépôt
freqtrade/freqtrade-strategies, GPL-3.0) — règles RÉÉCRITES ici, pas de code copié. Bougies de 5 min, BTC et ETH, 2022-2026.
Entrée : la moyenne exponentielle 20 croise au-dessus de la 50, bougie Heikin-Ashi verte et au-dessus de la moyenne 20.
Sortie : objectif de gain dégressif (5 % tout de suite, 4 % après 20 min, 3 % après 30 min, 1 % après 60 min), stop à −10 %,
ou signal inverse (moyenne 50 croise au-dessus de la 100, bougie Heikin-Ashi rouge sous la moyenne 20). Contrôles sur les clôtures de 5 min
(approximation : freqtrade regarde aussi les plus hauts / plus bas en cours de bougie). Frais 0,11 % par ordre.
Usage : python3 trading/daytrading/training_freqtrade001.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import numpy as np
import pandas as pd

from daytrading.donnees import bougies
from daytrading.moteur import backtest, bilan


def heikin_ashi(df):
    ha_close = (df.open + df.high + df.low + df.close) / 4
    ha_open = ha_close.copy()
    vals = ha_open.to_numpy().copy()
    o, c = df.open.values, ha_close.values
    vals[0] = (o[0] + df.close.values[0]) / 2
    for i in range(1, len(df)):
        vals[i] = (vals[i - 1] + c[i - 1]) / 2
    return pd.Series(vals, index=df.index), ha_close


def decisions(df: pd.DataFrame) -> pd.Series:
    e20, e50, e100 = (df.close.ewm(span=n, adjust=False).mean() for n in (20, 50, 100))
    ha_o, ha_c = heikin_ashi(df)
    cross = lambda a, b: (a > b) & (a.shift(1) <= b.shift(1))
    enter = (cross(e20, e50) & (ha_c > e20) & (ha_o < ha_c)).values
    leave = (cross(e50, e100) & (ha_c < e20) & (ha_o > ha_c)).values
    close = df.close.values
    roi = [(60, 0.01), (30, 0.03), (20, 0.04), (0, 0.05)]
    dec, pos, entry_i = np.zeros(len(df)), 0.0, 0
    for i in range(len(df)):
        if pos == 0 and enter[i]:
            pos, entry_i = 1.0, i + 1
        elif pos == 1 and i >= entry_i:
            ref = df.open.values[entry_i] if entry_i < len(df) else close[i]
            gain = close[i] / ref - 1
            minutes = (i - entry_i + 1) * 5
            target = next(r for m, r in roi if minutes >= m)
            if gain >= target or gain <= -0.10 or leave[i]:
                pos = 0.0
        dec[i] = pos
    return pd.Series(dec, index=df.index)


def main():
    md = ["# Stratégie open source « Strategy001 » (freqtrade), réécrite et rejouée honnêtement (5 min, frais 0,11 %)", "",
          "| Actif | Avant frais 2022-2026 /an | Après frais /an | Perte max | Trades/an | % gagnants (net) |", "|---|---|---|---|---|---|"]
    for sym in ("BTCUSDT", "ETHUSDT"):
        df = bougies(sym, "5m", "2022-01-01", "2026-12-14")
        d = decisions(df)
        g, n = bilan(backtest(df, d, cout=0.0), 105120), backtest(df, d)
        b = bilan(n, 105120)
        pos = n.position
        tid = (pos.diff() > 0).cumsum()[pos > 0]
        per_trade = (1 + n.rendement[pos > 0]).groupby(tid).prod() - 1
        years = (df.index[-1] - df.index[0]).days / 365.25
        md.append(f"| {sym[:3]} | {g['rendement_annuel']:+.1%} | {b['rendement_annuel']:+.1%} | {b['perte_max']:.0%} | {len(per_trade) / years:.0f} | "
                  f"{(per_trade > 0).mean():.0%} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_freqtrade001_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

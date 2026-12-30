"""Day trading — exercice : « UniversalMACD » du dépôt freqtrade-strategies (GPL-3.0), règles RÉÉCRITES. Bougies de 5 min, BTC et ETH, 2022-2026.
Indicateur : umacd = EMA12 / EMA26 − 1. Entrée : umacd entre −1,416 % et −1,176 % (réglages publiés, issus d'une optimisation sur le passé).
Signal de sortie publié INOPÉRANT (intervalle vide : min > max) : sorties seulement par objectif dégressif (21,3 % tout de suite, 9,9 % après 27 min,
3 % après 60 min, 0 % après 164 min) et stop à −31,8 %. Frais 0,11 % par ordre.
Usage : python3 trading/daytrading/training_freqtrade_umacd.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import numpy as np
import pandas as pd

from daytrading.donnees import bougies
from daytrading.moteur import backtest, bilan


def decisions(df: pd.DataFrame) -> pd.Series:
    um = (df.close.ewm(span=12, adjust=False).mean() / df.close.ewm(span=26, adjust=False).mean() - 1).values
    enter = (um >= -0.01416) & (um <= -0.01176)
    close, opn = df.close.values, df.open.values
    roi = [(164, 0.0), (60, 0.03), (27, 0.099), (0, 0.213)]
    dec, pos, entry_i = np.zeros(len(df)), 0.0, 0
    for i in range(len(df)):
        if pos == 0 and enter[i] and i + 1 < len(df):
            pos, entry_i = 1.0, i + 1
        elif pos == 1 and i >= entry_i:
            gain = close[i] / opn[entry_i] - 1
            minutes = (i - entry_i + 1) * 5
            target = next(r for m, r in roi if minutes >= m)
            if gain >= target or gain <= -0.318:
                pos = 0.0
        dec[i] = pos
    return pd.Series(dec, index=df.index)


def main():
    md = ["# « UniversalMACD » (freqtrade), réécrite et rejouée (5 min, frais 0,11 %)", "",
          "| Actif | Avant frais /an | Après frais /an | Perte max | Trades/an | % gagnants (net) | Durée moyenne |", "|---|---|---|---|---|---|---|"]
    for sym in ("BTCUSDT", "ETHUSDT"):
        df = bougies(sym, "5m", "2022-01-01", "2026-12-15")
        d = decisions(df)
        g, n = bilan(backtest(df, d, cout=0.0), 105120), backtest(df, d)
        b = bilan(n, 105120)
        pos = n.position
        tid = (pos.diff() > 0).cumsum()[pos > 0]
        per = (1 + n.rendement[pos > 0]).groupby(tid).prod() - 1
        dur = pos[pos > 0].groupby(tid).size().mean() * 5 / 60
        years = (df.index[-1] - df.index[0]).days / 365.25
        md.append(f"| {sym[:3]} | {g['rendement_annuel']:+.1%} | {b['rendement_annuel']:+.1%} | {b['perte_max']:.0%} | {len(per) / years:.0f} | "
                  f"{(per > 0).mean():.0%} | {dur:.1f} h |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_freqtrade_umacd_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

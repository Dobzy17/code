"""Day trading — exercice : durée de détention du rebond selon la volatilité du moment.
Règle fixée d'avance (pas de réglage) : si la volatilité des 7 derniers jours (écart-type des variations de 15 min) dépasse sa médiane des 365 jours précédents,
on garde 4 h au lieu de 2 h. Références : 2 h toujours (règle figée), 4 h toujours. Achat identique (−4 %, ordre limité, 0,2 % de pénétration).
Frais Revolut X : revente 0,09 % + 0,03 % d'écart. Usage : python3 trading/daytrading/training_rebond_duree_vol.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import numpy as np
import pandas as pd

from daytrading.donnees import bougies

PEN, COUT = 0.002, 0.0012


def sim(df: pd.DataFrame, mode: str) -> pd.Series:
    lo, opn, close = (df[x].to_numpy(float) for x in ("low", "open", "close"))
    ret = np.log(df.close).diff()
    vol = ret.rolling(672).std()
    haute = (vol > vol.rolling(35040, min_periods=8000).median()).to_numpy()
    out, i, n = {}, 0, len(df)
    while i < n - 17:
        lim = close[i] * 0.96
        if lo[i + 1] < lim * (1 - PEN):
            hold = {"2h": 8, "4h": 16, "vol": 16 if haute[i] else 8}[mode]
            end = i + 1 + hold
            out[df.index[i + 1]] = opn[end] / min(lim, opn[i + 1]) * (1 - COUT) - 1
            i = end
        else:
            i += 1
    return pd.Series(out, dtype=float)


def main() -> None:
    md = ["# Rebond : durée de détention selon la volatilité (frais Revolut X)", "",
          "| Actif | Durée | 2018-2023 (trades) | 2024-2026 (trades) |", "|---|---|---|---|"]
    for s in ("BTCUSDT", "ETHUSDT"):
        df = bougies(s, "15m", "2018-01-01", "2026-12-24")
        for lab, m in (("2 h toujours (règle figée)", "2h"), ("4 h toujours", "4h"), ("4 h si volatilité haute, sinon 2 h", "vol")):
            r = sim(df, m)
            a, b = r[r.index < "2024"], r[r.index >= "2024"]
            md.append(f"| {s[:3]} | {lab} | {(1 + a).prod() - 1:+.0%} ({len(a)}) | {(1 + b).prod() - 1:+.0%} ({len(b)}) |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_duree_vol_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

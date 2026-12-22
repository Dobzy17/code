"""Day trading — exercice : « échelle » d'ordres limités pour acheter PLUS quand la chute est plus forte.
Deux ordres posés en même temps à chaque clôture de 15 min : moitié du capital à −4 %, moitié à −X % (X = 6, 7 ou 8), même règle de pénétration (0,2 %).
Les deux sont revendus au marché 2 h après la PREMIÈRE exécution. Comparé à « tout à −4 % ». Aucune donnée du futur (ordres posés d'avance).
Frais Revolut X (0 % maker, 0,09 % taker) et Binance (0,10/0,10). X réglé sur 2018-2023, jugé sur 2024-2026.
Usage : python3 trading/daytrading/training_rebond_echelle.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies

PEN, HOLD = 0.002, 8


def ladder(df: pd.DataFrame, deep: float | None, mk: float, tk: float) -> pd.Series:
    lo, opn, close = (df[x].to_numpy(float) for x in ("low", "open", "close"))
    out, i, n = {}, 0, len(df)
    while i < n - HOLD - 1:
        l1 = close[i] * 0.96
        if lo[i + 1] < l1 * (1 - PEN):
            j = i + 1 + HOLD
            e1 = min(l1, opn[i + 1])
            r1 = opn[j] / e1 * (1 - mk) * (1 - tk) - 1
            if deep is None:
                r = r1
            else:
                l2 = close[i] * (1 - deep)
                hit = next((k for k in range(i + 1, j) if lo[k] < l2 * (1 - PEN)), None)   # 2e ordre servi avant la revente ?
                r2 = opn[j] / min(l2, opn[hit]) * (1 - mk) * (1 - tk) - 1 if hit is not None else 0.0
                r = 0.5 * r1 + 0.5 * r2                                                       # moitié non servie = reste en cash
            out[df.index[i + 1]] = r
            i = j
        else:
            i += 1
    return pd.Series(out, dtype=float)


def tot(s: pd.Series) -> float:
    return float((1 + s).prod() - 1)


def main() -> None:
    md = ["# Échelle d'ordres limités (−4 % + −X %) contre tout à −4 %", "",
          "| Actif | Frais | Variante | 2018-2023 | 2024-2026 |", "|---|---|---|---|---|"]
    for sym in ("BTCUSDT", "ETHUSDT"):
        df = bougies(sym, "15m", "2018-01-01", "2026-12-19")
        for fname, (mk, tk) in (("Revolut X", (0.0, 0.0009)), ("Binance", (0.001, 0.001))):
            for lab, deep in (("tout à −4 %", None), ("½ −4 % + ½ −6 %", 0.06), ("½ −4 % + ½ −7 %", 0.07), ("½ −4 % + ½ −8 %", 0.08)):
                r = ladder(df, deep, mk, tk)
                md.append(f"| {sym[:3]} | {fname} | {lab} | {tot(r[r.index < '2024']):+.0%} | {tot(r[r.index >= '2024']):+.0%} |")
    md.append("\nAttention : avec l'échelle, la moitié du capital reste souvent en cash (2e ordre non servi) ; la comparaison juste porte sur le même capital engagé.")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_echelle_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

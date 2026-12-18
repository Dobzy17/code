"""Day trading — exercice : la règle du rebond en ordre limité (leçon 120) tient-elle hors BTC/ETH ?
Règles EXACTES de rebond_fictif.py (−4 %, pénétration 0,2 %, sortie 2 h, frais maker 0,10 % / sortie 0,11 %), sans aucun réglage,
sur SOL, BNB, XRP, DOGE, ADA (Binance, bougies de 15 min). Avant 2024 = période de contrôle, 2024-2026 = jugement.
Test de sévérité en plus : pénétration exigée de 0,5 %. Usage : python3 trading/daytrading/training_rebond_altcoins.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.rebond_fictif import simulate

ALTS = ("SOLUSDT", "BNBUSDT", "XRPUSDT", "DOGEUSDT", "ADAUSDT")


def severe(df: pd.DataFrame, pen: float) -> pd.Series:
    """Même règle, pénétration plus exigeante (copie locale : rebond_fictif.py est figé)."""
    lo, opn, close = df.low.values, df.open.values, df.close.values
    out, i, n = {}, 0, len(df)
    while i < n - 9:
        limit = close[i] * 0.96
        if lo[i + 1] < limit * (1 - pen):
            j = i + 9
            out[df.index[i + 1]] = opn[j] / min(limit, opn[i + 1]) * 0.999 * 0.9989 - 1
            i = j
        else:
            i += 1
    return pd.Series(out, dtype=float)


def tot(s) -> float:
    return float((1 + pd.Series(s, dtype=float)).prod() - 1)


def main() -> None:
    md = ["# Rebond en ordre limité à −4 % sur d'autres cryptos (règles figées, aucun réglage)", "",
          "| Actif | Début | Trades avant 2024 / 2024-26 | Avant 2024 | 2024-2026 | Gain moyen 24-26 | 2024-26 avec 0,5 % sous la limite | Actif gardé 2024-26 |",
          "|---|---|---|---|---|---|---|---|"]
    for sym in ALTS:
        df = bougies(sym, "15m", "2018-01-01", "2026-12-17")
        t = pd.DataFrame(simulate(df))
        r = pd.Series(t.rendement.values, index=t.achat) if len(t) else pd.Series(dtype=float)
        a, b = r[r.index < "2024-01-01"], r[r.index >= "2024-01-01"]
        s = severe(df, 0.005)
        hold = df.close.iloc[-1] / df.close[df.index >= "2024-01-01"].iloc[0] - 1
        md.append(f"| {sym[:-4]} | {df.index[0].date()} | {len(a)} / {len(b)} | {tot(a):+.0%} | {tot(b):+.0%} | "
                  f"{b.mean() if len(b) else 0:+.2%} | {tot(s[s.index >= '2024-01-01']):+.0%} | {hold:+.0%} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_altcoins_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

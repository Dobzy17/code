"""Day trading — exercice : la règle « −6 % sous le plus haut de l'heure » sur les autres cryptos cotées en EUR sur Revolut X, AVEC le garde-fou
du panier (pas d'achat après −35 % en 7 jours), comparée à la règle du panier (−4 % sous la dernière clôture). Coûts Revolut X : revente 0,09 % + moitié de l'écart
mesuré la nuit (hypothèse prudente, cf. leçon 155). Jugé sur 2024-2026 ; LUNA et FTT en contrôle. Usage : python3 trading/daytrading/training_plushaut_alts.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies

PEN, HOLD, BARS_7D = 0.002, 8, 672
ECART = {"SOL": 0.0014, "BNB": 0.0024, "DOGE": 0.0017, "ADA": 0.0047, "LINK": 0.0003, "AVAX": 0.0029, "LUNA": 0.002, "FTT": 0.002}
PERIODE = {"SOL": "2020-09-01", "AVAX": "2020-10-01", "DOGE": "2019-08-01", "LUNA": "2020-08-01", "FTT": "2020-01-01"}
FIN = {"LUNA": "2022-05-13", "FTT": "2022-11-30"}


def sim(df: pd.DataFrame, x: float, w: int, cout: float) -> pd.Series:
    lo, opn, close = (df[c].to_numpy(float) for c in ("low", "open", "close"))
    ref = df.close.rolling(w).max().to_numpy(float)
    past = df.close.shift(BARS_7D).to_numpy(float)
    out, i, n = {}, w, len(df)
    while i < n - HOLD - 1:
        if past[i] == past[i] and close[i] / past[i] - 1 < -0.35:
            i += 1
            continue
        lim = ref[i] * (1 - x)
        if lo[i + 1] < lim * (1 - PEN):
            j = i + 1 + HOLD
            out[df.index[i + 1]] = opn[j] / min(lim, opn[i + 1]) * (1 - cout) - 1
            i = j
        else:
            i += 1
    return pd.Series(out, dtype=float)


def main() -> None:
    md = ["# « Plus haut de l'heure −6 % » contre « −4 % » sur les autres cryptos (garde-fou −35 %/7 j, coûts Revolut X)", "",
          "| Actif | −4 % : 2018-23 / 2024-26 (trades 24-26) | Plus haut −6 % : 2018-23 / 2024-26 (trades 24-26) |", "|---|---|---|"]
    for a, e in ECART.items():
        df = bougies(f"{a}USDT", "15m", PERIODE.get(a, "2018-01-01"), FIN.get(a, "2026-12-24"))
        cells = []
        for x, w in ((0.04, 1), (0.06, 4)):
            r = sim(df, x, w, 0.0009 + e / 2)
            p, q = r[r.index < "2024"], r[r.index >= "2024"]
            cells.append(f"{(1 + p).prod() - 1:+.0%} / " + (f"{(1 + q).prod() - 1:+.0%} ({len(q)})" if len(q) else "—"))
        md.append(f"| {a} | " + " | ".join(cells) + " |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_plushaut_alts_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

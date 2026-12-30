"""Day trading — exercice : rebond en ordre limité sur des bougies de 5 MIN (plus d'occasions que sur 15 min ?).
À chaque clôture de 5 min : ordre limité à −X % sous la clôture, valable pour la bougie suivante ; exécution si le plus bas passe 0,2 % sous la limite ;
revente au marché 2 h après (24 bougies). X réglé sur 2018-2023 parmi 2,5 / 3 / 3,5 / 4 %, jugé sur 2024-2026. Frais Revolut X (0 % / 0,09 %) et Bitvavo (0,15/0,25).
Comparé à la règle figée sur 15 min. Usage : python3 trading/daytrading/training_rebond_5m.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.rebond_fictif import simulate as sim15

PEN = 0.002


def sim(df: pd.DataFrame, drop: float, hold: int) -> pd.Series:
    lo, opn, close = (df[x].to_numpy(float) for x in ("low", "open", "close"))
    out, i, n = {}, 0, len(df)
    while i < n - hold - 1:
        lim = close[i] * (1 - drop)
        if lo[i + 1] < lim * (1 - PEN):
            j = i + 1 + hold
            out[df.index[i + 1]] = opn[j] / min(lim, opn[i + 1])
            i = j
        else:
            i += 1
    return pd.Series(out, dtype=float)


def tot(g: pd.Series, mk: float, tk: float) -> float:
    return float((g * (1 - mk) * (1 - tk)).prod() - 1)


def main() -> None:
    fees = {"Revolut X": (0.0, 0.0009), "Bitvavo": (0.0015, 0.0025)}
    md = ["# Rebond en ordre limité : bougies de 5 min contre 15 min", "",
          "| Actif | Variante | Trades 18-23 / 24-26 | Revolut X 18-23 | Revolut X 24-26 | Bitvavo 18-23 | Bitvavo 24-26 |", "|---|---|---|---|---|---|---|"]
    for s in ("BTCUSDT", "ETHUSDT"):
        d5 = bougies(s, "5m", "2018-01-01", "2026-12-19")
        t15 = pd.DataFrame(sim15(bougies(s, "15m", "2018-01-01", "2026-12-19")))
        variants = {"15 min, −4 % (règle figée)": pd.Series((t15.prix_vente / t15.prix_achat).values, index=t15.achat)}
        for x in (0.025, 0.03, 0.035, 0.04):
            variants[f"5 min, −{x:.1%}"] = sim(d5, x, 24)
        for lab, g in variants.items():
            a, b = g[g.index < "2024"], g[g.index >= "2024"]
            cells = [f"{tot(p, *fees[f]):+.0%}" for f in fees for p in (a, b)]
            md.append(f"| {s[:3]} | {lab} | {len(a)} / {len(b)} | " + " | ".join(cells) + " |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_5m_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

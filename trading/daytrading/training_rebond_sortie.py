"""Day trading — exercice : rebond en ordre limité à −4 % (leçon 120) avec une sortie plus intelligente.
Entrée identique à rebond_fictif.py. Sorties comparées :
- durée fixe (1 h, 2 h = référence, 4 h), revente au marché (frais 0,11 %) ;
- objectif de gain : ordre de VENTE LIMITÉ à +X % au-dessus du prix d'achat, posé dès l'achat (frais maker 0,10 %),
  servi seulement si le plus haut passe 0,2 % AU-DESSUS (même prudence qu'à l'achat), sinon revente au marché au bout de 2 h.
  La bougie d'achat ne compte pas pour la vente (on ne sait pas si le haut a eu lieu avant ou après le bas).
Réglage 2018-2023, jugement 2024-2026. Usage : python3 trading/daytrading/training_rebond_sortie.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies

DROP, PEN, MAKER, TAKER = 0.04, 0.002, 0.001, 0.0011


def simulate(df: pd.DataFrame, hold: int, tp: float | None) -> pd.Series:
    lo, hi, opn, close = df.low.values, df.high.values, df.open.values, df.close.values
    out, i, n = {}, 0, len(df)
    while i < n - hold - 1:
        limit = close[i] * (1 - DROP)
        if lo[i + 1] < limit * (1 - PEN):
            entry, end = min(limit, opn[i + 1]), i + 1 + hold
            ret, j = opn[end] / entry * (1 - MAKER) * (1 - TAKER) - 1, end
            if tp is not None:
                target = entry * (1 + tp)
                for k in range(i + 2, end):
                    if hi[k] > target * (1 + PEN):
                        ret, j = (max(target, opn[k]) / entry) * (1 - MAKER) ** 2 - 1, k + 1
                        break
            out[df.index[i + 1]] = ret
            i = j
        else:
            i += 1
    return pd.Series(out, dtype=float)


def tot(s: pd.Series) -> float:
    return (1 + s).prod() - 1


def main() -> None:
    variants = [("Durée fixe 1 h", 4, None), ("Durée fixe 2 h (référence)", 8, None), ("Durée fixe 4 h", 16, None),
                ("Objectif +1 % sinon 2 h", 8, 0.01), ("Objectif +2 % sinon 2 h", 8, 0.02), ("Objectif +3 % sinon 2 h", 8, 0.03)]
    md = ["# Rebond en ordre limité à −4 % : quelle sortie ?", "",
          "| Sortie | BTC 2018-23 | BTC 2024-26 | ETH 2018-23 | ETH 2024-26 | Trades 24-26 (BTC/ETH) |", "|---|---|---|---|---|---|"]
    data = {s: bougies(s, "15m", "2018-01-01", "2026-12-17") for s in ("BTCUSDT", "ETHUSDT")}
    for name, hold, tp in variants:
        cells, ntr = [], []
        for s in data:
            r = simulate(data[s], hold, tp)
            cells += [f"{tot(r[r.index < '2024-01-01']):+.0%}", f"{tot(r[r.index >= '2024-01-01']):+.0%}"]
            ntr.append(str((r.index >= "2024-01-01").sum()))
        md.append(f"| {name} | " + " | ".join(cells) + f" | {'/'.join(ntr)} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_sortie_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

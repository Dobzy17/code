"""Suite de training_rebond_seuils_revolut.py : test de sévérité de la forme B (limite sous la plus haute clôture de la dernière heure).
1. Seuils au-delà de la grille (−7, −8 %) : le meilleur réglage était au bord (−6 %).
2. Résultat sans les 5 % meilleurs trades (dépendance aux gros rebonds).
3. Actifs effondrés LUNA et FTT, et cryptos du panier, comparés à la forme A (règle figée −4 %).
Coûts Revolut X. Usage : python3 trading/daytrading/training_rebond_plushaut_severite.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.training_rebond_seuils_revolut import sim


def sans_top(r: pd.Series) -> float:
    k = max(1, int(len(r) * 0.05))
    return (1 + r.sort_values().iloc[:-k]).prod() - 1


def main() -> None:
    md = ["# Sévérité de la forme B (plus haut de la dernière heure)", "", "## 1-2. BTC/ETH", "",
          "| Actif | Seuil | 2018-23 | 2024-26 (trades) | 2024-26 sans les 5 % meilleurs | 2018-23 sans les 5 % meilleurs |", "|---|---|---|---|---|---|"]
    for s in ("BTCUSDT", "ETHUSDT"):
        df = bougies(s, "15m", "2018-01-01", "2026-12-24")
        for lab, x, w in (("A −4 % (figée)", 0.04, 1), ("B −5 %", 0.05, 4), ("B −6 %", 0.06, 4), ("B −7 %", 0.07, 4), ("B −8 %", 0.08, 4)):
            r = sim(df, x, w)
            a, b = r[r.index < "2024"], r[r.index >= "2024"]
            md.append(f"| {s[:3]} | {lab} | {(1 + a).prod() - 1:+.0%} | {(1 + b).prod() - 1:+.0%} ({len(b)}) | {sans_top(b):+.0%} | {sans_top(a):+.0%} |")
    md += ["", "## 3. Autres cryptos, dont effondrées (période entière)", "", "| Actif | Période | A −4 % (trades) | B −6 % (trades) |", "|---|---|---|---|"]
    for s, (d0, d1) in {"LUNAUSDT": ("2020-08-01", "2022-05-13"), "FTTUSDT": ("2020-01-01", "2022-11-30"), "SOLUSDT": ("2020-09-01", "2026-12-24"),
                        "XRPUSDT": ("2018-06-01", "2026-12-24"), "ADAUSDT": ("2018-05-01", "2026-12-24"), "DOGEUSDT": ("2019-08-01", "2026-12-24")}.items():
        df = bougies(s, "15m", d0, d1)
        ra, rb = sim(df, 0.04, 1), sim(df, 0.06, 4)
        md.append(f"| {s[:-4]} | {d0[:7]} → {d1[:7]} | {(1 + ra).prod() - 1:+.0%} ({len(ra)}) | {(1 + rb).prod() - 1:+.0%} ({len(rb)}) |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_plushaut_severite_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

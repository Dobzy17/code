"""Day trading — exercice : la variance « à la baisse » réalisée (Lee & Wang, JFQA 2024 : la variance décomposée prédit les rendements crypto)
comme filtre des achats du rebond « plus haut de l'heure −6 % » (BTC/ETH, coûts Revolut X).
Semivariance basse = somme des carrés des variations négatives de 15 min sur 24 h. Règle fixée d'avance : on compare les trades selon que
la part de la variance à la baisse sur 24 h (semivariance basse / variance totale) est au-dessus ou au-dessous de sa médiane de 2018-2023.
Usage : python3 trading/daytrading/training_rebond_semivariance.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import numpy as np
import pandas as pd

from daytrading.donnees import bougies
from daytrading.training_rebond_seuils_revolut import sim


def main() -> None:
    md = ["# Rebond « plus haut de l'heure » selon la part de variance à la baisse des 24 h précédentes", "",
          "| Actif | Seuil (médiane 18-23) | Part basse > seuil : 18-23 / 24-26 (trades 24-26) | Part basse ≤ seuil : 18-23 / 24-26 (trades 24-26) |", "|---|---|---|---|"]
    for s in ("BTCUSDT", "ETHUSDT"):
        df = bougies(s, "15m", "2018-01-01", "2026-12-24")
        r = np.log(df.close).diff()
        part = (r.clip(upper=0) ** 2).rolling(96).sum() / (r ** 2).rolling(96).sum()
        t = sim(df, 0.06, 4)
        sig = part.shift(1).reindex(t.index)                           # connue à la clôture de la bougie d'avant l'achat
        seuil = part[part.index < "2024"].median()
        a = t.index < "2024"
        f = lambda x: f"{(1 + x).prod() - 1:+.0%}"
        hi, lo = sig > seuil, sig <= seuil
        md.append(f"| {s[:3]} | {seuil:.2f} | {f(t[hi & a])} / {f(t[hi & ~a])} ({(hi & ~a).sum()}) | {f(t[lo & a])} / {f(t[lo & ~a])} ({(lo & ~a).sum()}) |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_semivariance_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

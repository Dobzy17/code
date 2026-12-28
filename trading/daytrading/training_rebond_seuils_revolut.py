"""Day trading — exercice : avec les frais quasi nuls de Revolut X (achat limité 0 %, revente 0,09 % + 0,03 % d'écart), un seuil plus proche
(−2 à −3,5 %) donne-t-il plus d'occasions ET plus de gain ? Deux formes d'ordre :
  A. limite sous la clôture de la dernière bougie de 15 min (règle figée, seuil variable) ;
  B. limite sous la plus haute clôture de la dernière heure (4 bougies) : attrape aussi les chutes en plusieurs bougies.
Seuil réglé sur 2018-2023, jugé sur 2024-2026. Usage : python3 trading/daytrading/training_rebond_seuils_revolut.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies

PEN, HOLD, COUT = 0.002, 8, 0.0012


def sim(df: pd.DataFrame, x: float, fenetre: int) -> pd.Series:
    lo, opn = df.low.to_numpy(float), df.open.to_numpy(float)
    ref = df.close.rolling(fenetre).max().to_numpy(float)
    out, i, n = {}, fenetre, len(df)
    while i < n - HOLD - 1:
        lim = ref[i] * (1 - x)
        if lo[i + 1] < lim * (1 - PEN):
            j = i + 1 + HOLD
            out[df.index[i + 1]] = opn[j] / min(lim, opn[i + 1]) * (1 - COUT) - 1
            i = j
        else:
            i += 1
    return pd.Series(out, dtype=float)


def main() -> None:
    md = ["# Rebond : seuils plus proches avec les frais de Revolut X", "",
          "| Actif | Forme | Seuil | 2018-2023 (trades) | 2024-2026 (trades) |", "|---|---|---|---|---|"]
    choix = []
    for s in ("BTCUSDT", "ETHUSDT"):
        df = bougies(s, "15m", "2018-01-01", "2026-12-24")
        for forme, w in (("A (dernière bougie)", 1), ("B (plus haut 1 h)", 4)):
            best = None
            for x in (0.02, 0.025, 0.03, 0.035, 0.04, 0.05, 0.06):
                r = sim(df, x, w)
                a, b = r[r.index < "2024"], r[r.index >= "2024"]
                va, vb = (1 + a).prod() - 1, (1 + b).prod() - 1
                md.append(f"| {s[:3]} | {forme} | −{x:.1%} | {va:+.0%} ({len(a)}) | {vb:+.0%} ({len(b)}) |")
                if best is None or va > best[0]:
                    best = (va, x, vb, len(b))
            choix.append(f"{s[:3]} {forme} : réglé −{best[1]:.1%} ({best[0]:+.0%}) → 2024-2026 {best[2]:+.0%} ({best[3]} trades)")
    md += ["", "Réglages choisis sur 2018-2023 : " + " ; ".join(choix) + "."]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_seuils_revolut_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

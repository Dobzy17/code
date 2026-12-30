"""Day trading — exercice : rebond à −4 %, sortie ANTICIPÉE dès que le prix est revenu au niveau d'avant la chute
(clôture de la bougie de signal, celle qui a servi à placer l'ordre), sinon revente 2 h après comme la règle figée.
Variante : retour à mi-chemin (moitié de la chute effacée). Sortie anticipée = ordre limité posé dès l'achat (frais maker),
servi seulement si le plus haut dépasse la cible de 0,2 % ; la bougie d'achat ne compte pas (ordre des haut/bas inconnu).
Frais Revolut X (0 % maker / 0,09 % taker). Règle fixée d'avance, pas de réglage. Usage : python3 trading/daytrading/training_rebond_sortie_anticipee.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies

PEN, HOLD, MK, TK = 0.002, 8, 0.0, 0.0009


def sim(df: pd.DataFrame, frac: float | None) -> pd.Series:
    lo, hi, opn, close = (df[x].to_numpy(float) for x in ("low", "high", "open", "close"))
    out, i, n = {}, 0, len(df)
    while i < n - HOLD - 1:
        lim = close[i] * 0.96
        if lo[i + 1] < lim * (1 - PEN):
            entry, end = min(lim, opn[i + 1]), i + 1 + HOLD
            r, nxt = opn[end] / entry * (1 - MK) * (1 - TK) - 1, end
            if frac is not None:
                target = entry + frac * (close[i] - entry)
                for k in range(i + 2, end):
                    if hi[k] > target * (1 + PEN):
                        r, nxt = max(target, opn[k]) / entry * (1 - MK) ** 2 - 1, k + 1
                        break
            out[df.index[i + 1]] = r
            i = nxt
        else:
            i += 1
    return pd.Series(out, dtype=float)


def main() -> None:
    md = ["# Rebond à −4 % : sortie anticipée au niveau d'avant la chute (frais Revolut X)", "",
          "| Actif | Sortie | 2018-2023 (trades) | 2024-2026 (trades) | Gain moyen 24-26 |", "|---|---|---|---|---|"]
    for s in ("BTCUSDT", "ETHUSDT"):
        df = bougies(s, "15m", "2018-01-01", "2026-12-19")
        for lab, frac in (("2 h fixes (règle figée)", None), ("retour au niveau d'avant la chute, sinon 2 h", 1.0), ("moitié de la chute effacée, sinon 2 h", 0.5)):
            r = sim(df, frac)
            a, b = r[r.index < "2024"], r[r.index >= "2024"]
            md.append(f"| {s[:3]} | {lab} | {(1 + a).prod() - 1:+.0%} ({len(a)}) | {(1 + b).prod() - 1:+.0%} ({len(b)}) | {b.mean():+.2%} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_sortie_anticipee_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

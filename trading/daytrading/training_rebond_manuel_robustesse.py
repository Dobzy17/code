"""Suite de training_rebond_manuel.py : variante C (deux passages par jour, 7 h et 19 h UTC, vente posée dès l'achat)
et robustesse de la variante A (combien des 20 réglages X/Y gagnent sur chaque période). Résultats ajoutés à training_rebond_manuel_results.md.
Usage : python3 trading/daytrading/training_rebond_manuel_robustesse.py
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import numpy as np
import pandas as pd

import daytrading.training_rebond_manuel as m
from daytrading.donnees import bougies

GRILLE = list(itertools.product((0.03, 0.04, 0.05, 0.06, 0.08), (0.01, 0.02, 0.03, 0.05)))


def sim2(df: pd.DataFrame, x: float, y: float) -> pd.Series:
    lo, hi, opn = (df[c].to_numpy(float) for c in ("low", "high", "open"))
    idx = df.index
    checks = np.flatnonzero(((idx.hour == 19) | (idx.hour == 7)) & (idx.minute == 0))
    out, c = {}, 0
    while c < len(checks) - 3:
        a, b = checks[c], checks[c + 1]
        lim = opn[a] * (1 - x)
        hit = np.flatnonzero(lo[a:b] < lim * (1 - m.PEN))
        if not len(hit):
            c += 1
            continue
        k = a + hit[0]
        e = min(lim, opn[k])
        t, end = e * (1 + y), checks[c + 2]
        s = np.flatnonzero(hi[k + 1:end] > t * (1 + m.PEN))
        out[idx[k]] = max(t, opn[k + 1 + s[0]]) / e - 1 if len(s) else opn[end] / e * (1 - m.COUT_MARCHE) - 1
        c += 2
    return pd.Series(out, dtype=float)


def main() -> None:
    rows = ["", "## Variante C : deux passages par jour (7 h et 19 h UTC), vente posée dès l'achat", "",
            "| Actif | Réglages positifs 2018-23 | Réglages positifs 2024-26 | Meilleur réglage 18-23 → 24-26 |", "|---|---|---|---|"]
    rob = ["", "## Robustesse de la variante A (un passage) : réglages gagnants sur les 20 testés", "", "| Actif | 2018-2023 | 2024-2026 |", "|---|---|---|"]
    for s in ("BTCUSDT", "ETHUSDT"):
        df = bougies(s, "15m", "2018-01-01", "2026-12-24")
        res = []
        for x, y in GRILLE:
            r = sim2(df, x, y)
            res.append((x, y, (1 + r[r.index < "2024"]).prod() - 1, (1 + r[r.index >= "2024"]).prod() - 1, (r.index >= "2024").sum()))
        d = pd.DataFrame(res, columns=["x", "y", "a", "b", "n"])
        bst = d.loc[d.a.idxmax()]
        rows.append(f"| {s[:3]} | {(d.a > 0).sum()}/20 | {(d.b > 0).sum()}/20 | −{bst.x:.0%}/+{bst.y:.0%} : {bst.a:+.0%} → {bst.b:+.0%} ({int(bst.n)} trades) |")
        a = b = 0
        for x, y in GRILLE:
            r = m.sim(df, x, y, True)
            a += (1 + r[r.index < "2024"]).prod() > 1
            b += (1 + r[r.index >= "2024"]).prod() > 1
        rob.append(f"| {s[:3]} | {a}/20 | {b}/20 |")
    out = "\n".join(rows + rob) + "\n"
    print(out)


if __name__ == "__main__":
    main()

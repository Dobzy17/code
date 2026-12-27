"""Day trading — exercice : version MANUELLE du rebond, faisable par une personne (pilote de 500 € accordé le 26/12/2026).
Une fois par jour à 19 h UTC (20 h Paris), l'utilisateur :
  1. annule l'ordre d'achat de la veille s'il n'a pas été servi, puis pose un achat limité à −X % sous le prix du moment ;
  2. si un achat a été servi, une vente limitée à +Y % au-dessus du prix d'achat est active :
     variante A : posée tout de suite après l'achat (alerte de l'appli) ; variante B : posée seulement au passage suivant (19 h).
  3. une position encore ouverte au deuxième passage après l'achat est revendue au marché.
Exécution limitée seulement si le prix dépasse la limite de 0,2 %. Coûts Revolut X : ordres limités 0 %, vente au marché 0,09 % + 0,10 % d'écart.
Réglage de X et Y sur 2018-2023, jugement sur 2024-2026. Usage : python3 trading/daytrading/training_rebond_manuel.py
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import numpy as np
import pandas as pd

from daytrading.donnees import bougies

PEN, COUT_MARCHE = 0.002, 0.0019


def sim(df: pd.DataFrame, x: float, y: float, immediat: bool) -> pd.Series:
    lo, hi, opn = (df[c].to_numpy(float) for c in ("low", "high", "open"))
    idx = df.index
    checks = np.flatnonzero((idx.hour == 19) & (idx.minute == 0))
    out, c = {}, 0
    while c < len(checks) - 3:
        a, b = checks[c], checks[c + 1]
        lim = opn[a] * (1 - x)
        hit = np.flatnonzero(lo[a:b] < lim * (1 - PEN))
        if not len(hit):
            c += 1
            continue
        k = a + hit[0]
        entry, target = min(lim, opn[k]), min(lim, opn[k]) * (1 + y)
        start = k + 1 if immediat else b
        end = checks[c + 2]                                   # deuxième passage après l'achat
        s = np.flatnonzero(hi[start:end] > target * (1 + PEN))
        if len(s):
            out[idx[k]] = max(target, opn[start + s[0]]) / entry - 1
        else:
            out[idx[k]] = opn[end] / entry * (1 - COUT_MARCHE) - 1
        c += 2
    return pd.Series(out, dtype=float)


def main() -> None:
    md = ["# Rebond en version manuelle (un passage par jour à 19 h UTC), coûts Revolut X", ""]
    for immediat, lab in ((True, "A : vente posée dès l'achat"), (False, "B : vente posée au passage suivant")):
        md += [f"## Variante {lab}", "", "| Actif | X / Y réglés sur 2018-23 | 2018-2023 (trades) | 2024-2026 (trades) | 2024-26 avec X=4 %, Y=2 % |", "|---|---|---|---|---|"]
        for s in ("BTCUSDT", "ETHUSDT"):
            df = bougies(s, "15m", "2018-01-01", "2026-12-24")
            best = None
            for x, y in itertools.product((0.03, 0.04, 0.05, 0.06, 0.08), (0.01, 0.02, 0.03, 0.05)):
                r = sim(df, x, y, immediat)
                v = (1 + r[r.index < "2024"]).prod() - 1
                if best is None or v > best[0]:
                    best = (v, x, y, r)
            v, x, y, r = best
            b = r[r.index >= "2024"]
            ref = sim(df, 0.04, 0.02, immediat)
            rb = ref[ref.index >= "2024"]
            md.append(f"| {s[:3]} | −{x:.0%} / +{y:.0%} | {v:+.0%} ({(r.index < '2024').sum()}) | {(1 + b).prod() - 1:+.0%} ({len(b)}) | {(1 + rb).prod() - 1:+.0%} ({len(rb)}) |")
        md.append("")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_manuel_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

"""Day trading — exercice : revente du rebond figé en ordre LIMITÉ au bout de 2 h (prix d'ouverture + 0,1 %, frais 0 %, pas d'écart payé),
avec repli au marché 15 min plus tard si l'ordre n'est pas servi (0,09 % + moitié de l'écart). Comparée à la revente au marché à 2 h.
Écarts testés : 0,05 % (habituel) et 0,20 % (nuits de week-end/fêtes mesurées fin décembre). Usage : python3 trading/daytrading/training_rebond_sortie_limite2.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.rebond_fictif import simulate

PEN = 0.002


def main() -> None:
    md = ["# Revente du rebond : limitée à +0,1 % avec repli au marché, contre marché direct (Revolut X)", "",
          "| Actif | Écart | Marché 2018-23 | Marché 24-26 | Limitée 2018-23 | Limitée 24-26 | Part servie en limité |", "|---|---|---|---|---|---|---|"]
    for s in ("BTCUSDT", "ETHUSDT"):
        df = bougies(s, "15m", "2018-01-01", "2026-12-24")
        t = pd.DataFrame(simulate(df))
        pos = df.index.get_indexer(t.vente)
        hi, opn = df.high.to_numpy(float), df.open.to_numpy(float)
        for e in (0.0005, 0.002):
            cm = 0.0009 + e / 2
            marche = t.prix_vente / t.prix_achat * (1 - cm) - 1
            lim_px = t.prix_vente * 1.001
            servi = hi[pos] > lim_px * (1 + PEN)
            repli = opn[pos + 1]
            limite = pd.Series(servi).map({True: 1, False: 0}).astype(bool)
            r = (lim_px / t.prix_achat - 1).where(limite, repli / t.prix_achat * (1 - cm) - 1)
            a, b = t.achat < "2024", t.achat >= "2024"
            f = lambda x: f"{(1 + x).prod() - 1:+.0%}"
            md.append(f"| {s[:3]} | {e:.2%} | {f(marche[a])} | {f(marche[b])} | {f(r[a])} | {f(r[b])} | {servi.mean():.0%} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_sortie_limite2_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

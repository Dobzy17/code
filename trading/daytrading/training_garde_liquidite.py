"""Day trading — exercice : garde-fou de LIQUIDITÉ pour le panier de rebond, testé sur des actifs effondrés (LUNA, FTT) et sur le panier.
Garde fixée d'avance : pas d'achat si le volume en dollars des dernières 24 h est inférieur à 25 % de sa médiane des 90 jours précédents
(un marché qui se vide). Comparée au garde-fou de chute (−35 % sur 7 jours) déjà dans rebond_panier_fictif.py, utilisé tel quel.
Usage : python3 trading/daytrading/training_garde_liquidite.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.rebond_panier_fictif import simulate

ACTIFS = {"LUNAUSDT": ("2020-08-01", "2022-05-13"), "FTTUSDT": ("2020-01-01", "2022-11-30"),
          "SOLUSDT": ("2020-09-01", "2026-12-24"), "BNBUSDT": ("2018-01-01", "2026-12-24"), "XRPUSDT": ("2018-06-01", "2026-12-24"),
          "DOGEUSDT": ("2019-08-01", "2026-12-24"), "ADAUSDT": ("2018-05-01", "2026-12-24")}


def main() -> None:
    md = ["# Garde-fou de liquidité (volume 24 h < 25 % de la médiane 90 j) sur le rebond du panier", "",
          "| Actif | Période | Garde chute seule : trades, total | + garde liquidité : trades, total | Trades bloqués : gain moyen |", "|---|---|---|---|---|"]
    for s, (a, b) in ACTIFS.items():
        df = bougies(s, "15m", a, b)
        usd = (df.volume * df.close).rolling(96).sum()
        faible = usd < 0.25 * usd.rolling(96 * 90, min_periods=96 * 30).median()
        t = pd.DataFrame(simulate(df))
        if t.empty:
            continue
        sig = df.index.get_indexer(t.achat) - 1                      # décision à la clôture de la bougie d'avant
        t["bloque"] = faible.to_numpy()[sig]
        keep = t[~t.bloque]
        bl = t[t.bloque]
        md.append(f"| {s[:-4]} | {a[:7]} → {b[:7]} | {len(t)}, {(1 + t.rendement).prod() - 1:+.0%} | {len(keep)}, {(1 + keep.rendement).prod() - 1:+.0%} | "
                  f"{(f'{bl.rendement.mean():+.2%} ({len(bl)})' if len(bl) else '—')} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_garde_liquidite_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

"""Day trading — exercice : filtre de marché pour le rebond en ordre limité à −4 % (leçon 122 : 2019 perdante).
Idée : ne poser l'ordre que si le marché est sain, mesuré sur la clôture JOURNALIÈRE de la veille (connue à l'avance) :
  F1 = BTC au-dessus de sa moyenne 200 jours ; F2 = l'actif lui-même au-dessus de sa moyenne 200 jours ; F3 = l'INVERSE (marché baissier seulement).
Règles du rebond identiques à rebond_fictif.py. Choix du filtre sur 2018-2023, jugement 2024-2026. Usage : python3 trading/daytrading/training_rebond_filtre.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.rebond_fictif import simulate


def above_sma(df15: pd.DataFrame, n: int = 200) -> pd.Series:
    d = df15.close.resample("1D").last()
    ok = (d > d.rolling(n).mean()).shift(1)                 # décision avec la clôture d'HIER
    return ok.reindex(df15.index, method="ffill").fillna(False).astype(bool)


def tot(s: pd.Series) -> float:
    return float((1 + s).prod() - 1)


def main() -> None:
    data = {s: bougies(s, "15m", "2017-06-01", "2026-12-18") for s in ("BTCUSDT", "ETHUSDT")}
    btc_ok = above_sma(data["BTCUSDT"])
    md = ["# Rebond à −4 % : faut-il filtrer selon la tendance du marché ?", "",
          "| Actif | Filtre | 2018-2023 (trades) | 2024-2026 (trades) | 2019 |", "|---|---|---|---|---|"]
    for sym, df in data.items():
        t = pd.DataFrame(simulate(df))
        r = pd.Series(t.rendement.values, index=t.achat)
        r = r[r.index >= "2018-01-01"]
        own = above_sma(df)
        for lab, keep in (("aucun", pd.Series(True, index=r.index)), ("BTC > moy. 200 j", btc_ok.reindex(r.index)),
                          ("actif > moy. 200 j", own.reindex(r.index)), ("marché baissier seulement", ~btc_ok.reindex(r.index))):
            x = r[keep.values]
            a, b, y = x[x.index < "2024"], x[x.index >= "2024"], x[x.index.year == 2019]
            md.append(f"| {sym[:3]} | {lab} | {tot(a):+.0%} ({len(a)}) | {tot(b):+.0%} ({len(b)}) | {tot(y):+.0%} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_filtre_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

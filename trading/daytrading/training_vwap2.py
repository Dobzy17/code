"""Day trading — exercice : confirmer le retour au VWAP (leçon 104). Variantes :
- actif : BTC, ETH, ou les deux (capital partagé en deux) ;
- filtre de tendance quotidien : n'acheter que si l'actif est au-dessus de sa moyenne 150 j (connue à la clôture de la veille) ;
- seuils k = 1,75 / 2 / 2,25 / 2,5 (zone de robustesse).
Mesures : rendement après frais 2018-2023 / 2024-2026, perte max, trades par semaine.
Usage : python3 trading/daytrading/training_vwap2.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.moteur import backtest, bilan
from daytrading.training_vwap import vwap_decisions


def trend_ok(df: pd.DataFrame) -> pd.Series:
    daily = df.close.resample("1D").last()
    ok = (daily > daily.rolling(150).mean()).shift(1)                # tendance connue à la clôture de la veille
    return ok.reindex(df.index.normalize()).fillna(False).set_axis(df.index).astype(bool)


def run(sym: str, k: float, filtre: bool):
    df = bougies(sym, "15m", "2018-01-01", "2026-12-12")
    d = vwap_decisions(df, k)
    if filtre:
        ok = trend_ok(df)
        # on n'ouvre pas de position si la tendance est baissière ; une position ouverte se termine normalement
        entry = (d.diff() > 0) & ~ok
        blocked_days = entry.groupby(df.index.normalize()).transform("max") & ~ok
        d = d.where(~blocked_days, 0.0)
    return backtest(df, d)


def main():
    md = ["# Retour au VWAP : confirmation (15 min, frais 0,11 % par ordre)", "",
          "| Actif | Filtre de tendance | k | 2018-2023 /an | 2024-2026 /an | Perte max 2024+ | Trades/semaine 2024+ |", "|---|---|---|---|---|---|---|"]
    for sym in ("BTCUSDT", "ETHUSDT"):
        for filtre in (False, True):
            for k in (1.75, 2.0, 2.25, 2.5):
                r = run(sym, k, filtre)
                a, b = bilan(r[:"2023"], 35040), bilan(r["2024":], 35040)
                weeks = (r["2024":].index[-1] - r["2024":].index[0]).days / 7
                md.append(f"| {sym[:3]} | {'oui' if filtre else 'non'} | {k} | {a['rendement_annuel']:+.1%} | {b['rendement_annuel']:+.1%} | "
                          f"{b['perte_max']:.0%} | {b['ordres'] / 2 / weeks:.2f} |")
    # combinaison BTC + ETH, k = 2, sans filtre, capital partagé
    rb, re = run("BTCUSDT", 2.0, False), run("ETHUSDT", 2.0, False)
    comb = pd.DataFrame({"rendement": (rb.rendement + re.rendement.reindex(rb.index).fillna(0)) / 2,
                         "ordres": rb.ordres + re.ordres.reindex(rb.index).fillna(0),
                         "position": rb.position + re.position.reindex(rb.index).fillna(0)})
    a, b = bilan(comb[:"2023"], 35040), bilan(comb["2024":], 35040)
    weeks = (comb["2024":].index[-1] - comb["2024":].index[0]).days / 7
    md.append(f"| BTC+ETH (moitié chacun) | non | 2.0 | {a['rendement_annuel']:+.1%} | {b['rendement_annuel']:+.1%} | {b['perte_max']:.0%} | "
              f"{b['ordres'] / 2 / weeks:.2f} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_vwap2_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

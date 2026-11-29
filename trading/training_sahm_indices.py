"""Hors marché : la règle de Sahm (leçon 51) protège-t-elle AUSSI d'autres marchés que le S&P 500 ?
Nasdaq 100 (^NDX), petites capitalisations US (^RUT), actions hors États-Unis (EFA), Monde (ACWI) :
cours sans dividendes (même biais pour toutes les variantes), cash rémunéré, frais 0,20 %, signal connu 35 jours après le mois.
Usage : python3 trading/training_sahm_indices.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pandas as pd

import backtest as bt
from data import load_prices
from training_curve import fred, run

P = 252


def main():
    sahm = fred("SAHMREALTIME")
    sahm.index = sahm.index + pd.Timedelta(days=35)
    rf = load_prices(["^IRX"], start="1976-01-01")["^IRX"]
    md = ["# Règle de Sahm sur plusieurs indices", "",
          "| Indice | Depuis | Toujours investi : rendement/an | Avec Sahm | Perte max sans / avec | Signaux sur la période |",
          "|---|---|---|---|---|---|"]
    for t, lab in (("^GSPC", "S&P 500"), ("^NDX", "Nasdaq 100"), ("^RUT", "Petites capitalisations US"),
                   ("EFA", "Actions hors États-Unis"), ("ACWI", "Monde")):
        px = load_prices([t], start="1976-01-01")[t].dropna()
        r = px.pct_change().dropna()
        trig = sahm.reindex(r.index, method="ffill") >= 0.5
        n_sig = int((trig & ~trig.shift(1, fill_value=False)).sum())
        a = run(r, pd.Series(1.0, index=r.index), rf)
        b = run(r, (~trig).astype(float), rf)
        ma, mb = bt.metrics(a / a.iloc[0], P), bt.metrics(b / b.iloc[0], P)
        md.append(f"| {lab} | {r.index[0].year} | {ma['rendement_annuel']:+.1%} | {mb['rendement_annuel']:+.1%} | "
                  f"{ma['perte_max']:.0%} / {mb['perte_max']:.0%} | {n_sig} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_sahm_indices_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

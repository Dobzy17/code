"""Autres marchés : qu'est-ce qui protège vraiment quand l'inflation est forte ? Inflation US sur 12 mois (FRED CPIAUCSL,
connue environ 2 semaines après la fin du mois : utilisée avec 1 mois de décalage). Rendement des 12 mois SUIVANTS selon
le niveau d'inflation connu, 2006-2026 : actions (SPY), obligations (IEF), obligations indexées (TIP), or (GLD),
matières premières (DBC), immobilier (VNQ), BTC.
Usage : python3 trading/training_inflation.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pandas as pd

from data import load_prices
from training_curve import fred

ASSETS = {"SPY": "Actions US", "IEF": "Obligations d'État", "TIP": "Obligations indexées", "GLD": "Or", "DBC": "Matières premières",
          "VNQ": "Immobilier coté", "BTC-USD": "Bitcoin"}


def main():
    cpi = fred("CPIAUCSL")
    infl = (cpi / cpi.shift(12) - 1).resample("ME").last().shift(1)       # connue le mois suivant
    px = load_prices(list(ASSETS), start="2005-01-01").resample("ME").last()
    fwd = px.shift(-12) / px - 1
    d = fwd.join(infl.rename("inflation"), how="inner").loc["2006":]
    regimes = {"Inflation < 2 %": d.inflation < 0.02, "2 à 4 %": (d.inflation >= 0.02) & (d.inflation < 0.04),
               "Forte (≥ 4 %)": d.inflation >= 0.04}
    md = ["# Qui protège quand l'inflation est forte ? (rendement des 12 mois suivants, médiane)", "",
          "| Actif | " + " | ".join(f"{k} ({int(m.sum())} mois)" for k, m in regimes.items()) + " |", "|---" * (len(regimes) + 1) + "|"]
    for t, lab in ASSETS.items():
        md.append(f"| {lab} | " + " | ".join(f"{d.loc[m, t].median():+.0%}" for m in regimes.values()) + " |")
    md += ["", f"Inflation US actuelle (connue) : {infl.dropna().iloc[-1]:.1%}. Les mois d'inflation forte se concentrent en 2008 et 2021-2023 : "
           "peu d'épisodes indépendants, prudence."]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_inflation_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

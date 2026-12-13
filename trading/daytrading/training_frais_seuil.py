"""Day trading — exercice : à partir de quel niveau de frais les stratégies intraday testées deviennent-elles rentables ?
Frais par ordre testés : 0 / 0,02 / 0,04 / 0,075 / 0,11 %. (Ordres « maker » = ordres limités qui attendent dans le carnet :
frais plus bas sur la plupart des plateformes, mais sans garantie d'exécution — non modélisé ici, ce qui rend le test optimiste.)
Usage : python3 trading/daytrading/training_frais_seuil.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from daytrading.donnees import bougies
from daytrading.moteur import backtest, bilan
from daytrading.training_orb import orb_decisions
from daytrading.training_vwap import vwap_decisions

FEES = (0.0, 0.0002, 0.0004, 0.00075, 0.0011)


def main():
    df = bougies("BTCUSDT", "15m", "2018-01-01", "2026-12-12")
    strats = {"Cassure d'ouverture 30 min (achat)": orb_decisions(df, 30, False), "Retour au VWAP k=2": vwap_decisions(df, 2.0),
              "Retour au VWAP k=1,5 (plus de trades)": vwap_decisions(df, 1.5)}
    md = ["# Seuil de frais : à quel coût par ordre le day trading devient-il rentable ? (BTC 15 min, 2024-2026, rendement/an)", "",
          "| Stratégie | " + " | ".join(f"{f * 100:.3g} %" for f in FEES) + " | Ordres/an |", "|---" * (len(FEES) + 2) + "|"]
    for name, d in strats.items():
        vals, n = [], 0
        for f in FEES:
            b = bilan(backtest(df, d, cout=f)["2024":], 35040)
            vals.append(b["rendement_annuel"])
            n = b["ordres"]
        md.append(f"| {name} | " + " | ".join(f"{v:+.1%}" for v in vals) + f" | {n / 2.95:.0f} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_frais_seuil_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

"""Hors marché : « Hash ribbons » (C. Edwards, 2019), signal on-chain très cité : la puissance de calcul moyenne 30 j repasse au-dessus de la
moyenne 60 j après une « capitulation » des mineurs (30 j < 60 j), confirmée par une tendance de prix courte positive (moyenne 10 j > 20 j).
Rendement de BTC après chaque signal, contre un jour quelconque. Données blockchain.info utilisées avec 1 jour de retard. Publié en 2019 :
seuls les signaux après 2019 sont « hors échantillon ».
Usage : python3 trading/training_hash_ribbons.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pandas as pd

from data import load_prices
from research import daily
from training_onchain import chart


def main():
    btc = daily(load_prices(["BTC-USD"], start="2014-01-01"))["BTC-USD"].dropna()
    hr = chart("hash-rate").reindex(btc.index).ffill().shift(1)
    m30, m60 = hr.rolling(30).mean(), hr.rolling(60).mean()
    capit = m30 < m60
    recov = (~capit) & capit.shift(1, fill_value=False)
    mom = btc.rolling(10).mean() > btc.rolling(20).mean()
    # signal : dans les 30 jours après la fin d'une capitulation, premier jour où la tendance courte est positive
    sig_days, pending = [], None
    for d in btc.index:
        if recov.get(d, False):
            pending = d
        if pending is not None and (d - pending).days <= 30 and mom.get(d, False):
            sig_days.append(d)
            pending = None
    fwd = {h: btc.shift(-h) / btc - 1 for h in (30, 90, 180)}
    md = ["# Hash ribbons : la fin de la capitulation des mineurs annonce-t-elle une hausse ?", "",
          "| Signal | BTC +30 j | +90 j | +180 j |", "|---|---|---|---|"]
    for d in sig_days:
        md.append(f"| {d.date()}{' (hors échantillon)' if d.year >= 2020 else ''} | " +
                  " | ".join("en cours" if pd.isna(fwd[h].get(d)) else f"{fwd[h][d]:+.0%}" for h in (30, 90, 180)) + " |")
    sig = pd.DatetimeIndex(sig_days)
    for lab, idx in (("Médiane après signal (tous)", sig), ("Médiane après signal (2020+)", sig[sig.year >= 2020])):
        md.append(f"| **{lab}** | " + " | ".join(f"{fwd[h].reindex(idx).median():+.0%}" for h in (30, 90, 180)) + " |")
    md.append("| **Médiane, n'importe quel jour** | " + " | ".join(f"{fwd[h].median():+.0%}" for h in (30, 90, 180)) + " |")
    md.append(f"\nAujourd'hui : capitulation des mineurs en cours ? **{'oui' if capit.iloc[-1] else 'non'}** "
              f"(moyenne 30 j {m30.iloc[-1] / 1e6:,.0f} contre 60 j {m60.iloc[-1] / 1e6:,.0f} EH/s).")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_hash_ribbons_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

"""Crypto (information) : peur extrême PROLONGÉE (indice ≤ 15 pendant au moins 20 jours de suite) : que fait BTC ensuite,
comparé à une peur extrême brève ? Mesuré à partir du jour où la série atteint 20 jours (connu ce jour-là).
Usage : python3 trading/training_long_fear.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pandas as pd

from data import load_prices
from research import daily
from training_feargreed import fng


def main():
    f = fng()
    btc = daily(load_prices(["BTC-USD"], start="2017-01-01"))["BTC-USD"].dropna()
    f = f.reindex(btc.index).ffill().dropna()
    low = f <= 15
    run = low.groupby((~low).cumsum()).cumsum()                     # jours consécutifs sous 15
    fwd = {h: btc.shift(-h) / btc - 1 for h in (30, 90, 180)}
    long_start = run.index[run == 20]
    short_start = run.index[(run == 1)]
    md = ["# Peur extrême prolongée (≥ 20 jours sous 15/100) : que fait BTC ensuite ?", "",
          "| Départ (20e jour de peur extrême) | +30 j | +90 j | +180 j |", "|---|---|---|---|"]
    for d in long_start:
        md.append(f"| {d.date()} | " + " | ".join("en cours" if pd.isna(fwd[h].get(d)) else f"{fwd[h][d]:+.0%}" for h in (30, 90, 180)) + " |")
    for lab, idx in (("**Médiane : peur prolongée (20e jour)**", long_start), ("**Médiane : 1er jour de peur extrême**", short_start)):
        md.append(f"| {lab} | " + " | ".join(f"{fwd[h].reindex(idx).median():+.0%}" for h in (30, 90, 180)) + " |")
    md.append("| **Médiane : n'importe quel jour** | " + " | ".join(f"{fwd[h].median():+.0%}" for h in (30, 90, 180)) + " |")
    md.append(f"\nAujourd'hui : {int(run.iloc[-1])} jours de suite sous 15/100.")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_long_fear_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

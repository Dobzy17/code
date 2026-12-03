"""Radar : les marchés « à fort potentiel » souvent cités. Pour chacun : (1) achat-conservation contre règle de tendance
(SMA150 séances, ±3 %) ; (2) que se passe-t-il dans les 12 mois APRÈS une année exceptionnelle (+50 % ou plus sur 12 mois) ?
Usage : python3 trading/training_hot_markets.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pandas as pd

import backtest as bt
import strategies as st
from data import clean_spikes, load_prices

P = 252
HOT = {"INDA": "Inde", "URA": "Uranium", "CPER": "Cuivre", "ITA": "Défense US", "SMH": "Semi-conducteurs",
       "EWZ": "Brésil", "XBI": "Biotech", "SLV": "Argent", "TAN": "Solaire", "ARKK": "Innovation (ARK)"}


def main():
    raw, fixed = clean_spikes(load_prices(list(HOT) + ["ACWI"], start="2000-01-01"))
    md = ["# Marchés « à fort potentiel » : tenir, suivre la tendance, ou se méfier après une année exceptionnelle ?", "",
          f"Corrections de données : {fixed or 'aucune'}.", "",
          "| Marché | Depuis | Achat-conservation /an | Perte max | Tendance /an | Perte max tendance | ACWI /an (même période, ou depuis 2008 si plus ancien) | "
          "12 mois après une année ≥ +50 % (médiane, cas) |", "|---|---|---|---|---|---|---|---|"]
    for t, lab in HOT.items():
        s = raw[t].dropna()
        p = s.to_frame()
        bh = bt.run(p, st.buy_hold(p))
        tr = bt.run(p, st.trend_band(p, 150, 0.03))
        ma, mt = bt.metrics(bh / bh.iloc[0], P), bt.metrics(tr / tr.iloc[0], P)
        a = raw["ACWI"].reindex(s.index).dropna()
        macwi = bt.metrics(a / a.iloc[0], P)["rendement_annuel"] if len(a) > 252 else float("nan")
        past = s / s.shift(252) - 1
        fwd = s.shift(-252) / s - 1
        hot = (past >= 0.5) & fwd.notna()
        # un cas par mois au plus, pour limiter le chevauchement
        cases = fwd[hot].resample("ME").first().dropna()
        after = f"{cases.median():+.0%} ({len(cases)} mois)" if len(cases) else "jamais"
        md.append(f"| {lab} ({t}) | {s.index[0].year} | {ma['rendement_annuel']:+.1%} | {ma['perte_max']:.0%} | "
                  f"{mt['rendement_annuel']:+.1%} | {mt['perte_max']:.0%} | {macwi:+.1%} | {after} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_hot_markets_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

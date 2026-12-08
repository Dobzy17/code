"""Crypto : pour chaque sortie puis rachat de la règle (SMA150 ±3 %) sur BTC depuis 2018 : baisse évitée (sortie → creux),
remontée « ratée » (creux → rachat), jours entre le creux et le rachat, et bilan (prix de rachat contre prix de vente).
Usage : python3 trading/training_reentry_cost.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pandas as pd

import strategies as st
from data import clean_spikes, load_prices
from research import daily


def main():
    md = ["# Le coût d'attendre la tendance pour racheter", ""]
    for t in ("BTC-USD", "ETH-USD"):
        p, _ = clean_spikes(daily(load_prices([t], start="2014-01-01")).loc["2017-11-09":])
        s = p[t].dropna()
        held = (st.trend_band(s.to_frame(), 150, 0.03)[t] > 0).astype(int)
        ch = held.diff().fillna(0)
        exits, entries = list(s.index[ch == -1]), list(s.index[ch == 1])
        rows = []
        for e in exits:
            nxt = next((d for d in entries if d > e), None)
            if nxt is None:
                win = s.loc[e:]
                rows.append({"sortie": e.date(), "baisse évitée": win.min() / s[e] - 1, "rachat": "en attente",
                             "remontée ratée": float("nan"), "jours creux→rachat": float("nan"), "rachat vs vente": float("nan")})
                continue
            win = s.loc[e:nxt]
            trough = win.idxmin()
            rows.append({"sortie": e.date(), "baisse évitée": win.min() / s[e] - 1, "rachat": nxt.date(),
                         "remontée ratée": s[nxt] / win.min() - 1, "jours creux→rachat": (nxt - trough).days,
                         "rachat vs vente": s[nxt] / s[e] - 1})
        df = pd.DataFrame(rows)
        big = df[df["baisse évitée"] <= -0.25]
        md += [f"## {t} : {len(df)} sorties depuis 2018", "",
               f"- Sorties suivies d'une baisse de plus de 25 % : **{len(big)}** ; baisse évitée médiane {big['baisse évitée'].median():.0%}.",
               f"- Remontée « ratée » entre le creux et le rachat (médiane, sorties terminées) : **{df['remontée ratée'].median():+.0%}**, "
               f"en {df['jours creux→rachat'].median():.0f} jours.",
               f"- Rachat moins cher que la vente : **{(df['rachat vs vente'] < 0).sum()} fois sur {df['rachat vs vente'].notna().sum()}** "
               f"(médiane {df['rachat vs vente'].median():+.0%}). Les rachats plus chers sont des faux signaux.", "",
               "| Sortie | Baisse évitée | Rachat | Remontée ratée | Jours creux→rachat | Rachat vs vente |", "|---|---|---|---|---|---|"]
        md += [f"| {r['sortie']} | {r['baisse évitée']:.0%} | {r['rachat']} | {r['remontée ratée']:+.0%} | {r['jours creux→rachat']:.0f} | {r['rachat vs vente']:+.0%} |"
               .replace("+nan%", "—").replace("| nan |", "| — |") for _, r in big.iterrows()]
        md.append("")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_reentry_cost_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

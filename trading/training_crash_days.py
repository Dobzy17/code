"""Crypto (information, pas une règle) : après une chute de plus de 10 % en un jour, que fait BTC ensuite ?
Et la règle de tendance était-elle déjà en cash ces jours-là ? BTC (Yahoo) depuis 2014.
Usage : python3 trading/training_crash_days.py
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
    p, _ = clean_spikes(daily(load_prices(["BTC-USD"], start="2014-01-01")))
    s = p["BTC-USD"].dropna()
    r = s.pct_change()
    held = st.trend_band(s.to_frame(), 150, 0.03)["BTC-USD"].shift(1)
    crash = r <= -0.10
    # un épisode = premier jour de chute, puis 7 jours sans compter
    days, last = [], None
    for d in s.index[crash]:
        if last is None or (d - last).days > 7:
            days.append(d)
        last = d
    fwd = {h: s.shift(-h) / s - 1 for h in (7, 30, 90)}
    rows = []
    for d in days:
        rows.append({"jour": d.date(), "chute": r[d], **{f"+{h} j": fwd[h].get(d) for h in fwd}, "robot en cash": held.get(d, 0) == 0})
    df = pd.DataFrame(rows)
    allf = {h: fwd[h].dropna() for h in fwd}
    md = ["# Après une chute de plus de 10 % en un jour (BTC, depuis 2014)", "",
          f"**{len(df)} épisodes.** La règle de tendance était DÉJÀ en cash dans **{df['robot en cash'].mean():.0%}** des cas.", "",
          "| | +7 jours | +30 jours | +90 jours |", "|---|---|---|---|",
          f"| Après une chute de > 10 % (médiane) | {df['+7 j'].median():+.0%} | {df['+30 j'].median():+.0%} | {df['+90 j'].median():+.0%} |",
          f"| N'importe quel jour (médiane) | {allf[7].median():+.0%} | {allf[30].median():+.0%} | {allf[90].median():+.0%} |",
          f"| % de cas en hausse après une chute | {(df['+7 j'] > 0).mean():.0%} | {(df['+30 j'] > 0).mean():.0%} | {(df['+90 j'] > 0).mean():.0%} |",
          "", "| Jour | Chute | +30 j | +90 j | Robot déjà en cash ? |", "|---|---|---|---|---|"]
    md += [f"| {x.jour} | {x.chute:+.0%} | {x['+30 j']:+.0%} | {x['+90 j']:+.0%} | {'oui' if x['robot en cash'] else 'non'} |".replace("+nan%", "en cours")
           for _, x in df.iterrows()]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_crash_days_results.md").write_text(out)
    print("\n".join(md[:9]))


if __name__ == "__main__":
    main()

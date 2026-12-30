"""Day trading — exercice : « la nuit contre la journée ». Une grande partie de la hausse des actions a lieu entre la clôture et l'ouverture
suivante (Cooper, Cliff & Gulen 2008 ; Kelly & Clark 2011 ; Lou, Polk & Skouras 2019). Stratégie « nuit » : acheter à la CLÔTURE, revendre à l'OUVERTURE.
Stratégie « journée » : l'inverse. Coût par aller-retour : 0,05 % (ETF très liquides, ordres aux enchères d'ouverture/clôture) et sévérité 0,10 %.
ATTENTION : une stratégie de nuit fait ~250 allers-retours par an, le coût décide de tout. Données journalières Yahoo (ouverture/clôture), 2000-2026.
Réglage : aucun (règle fixe). Juge : 2000-2015 contre 2016-2026. Usage : python3 trading/daytrading/training_nuit_journee.py
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import yfinance as yf

MARKETS = {"S&P 500 (SPY)": "SPY", "Nasdaq 100 (QQQ)": "QQQ", "Small caps (IWM)": "IWM", "Europe (FEZ)": "FEZ", "Japon (EWJ)": "EWJ",
           "Or (GLD)": "GLD", "Semi-conducteurs (SMH)": "SMH", "Énergie (XLE)": "XLE"}


def stats(s: pd.Series) -> str:
    s = s.dropna()
    if len(s) < 100:
        return "n/d"
    cap = (1 + s).cumprod()
    return f"{cap.iloc[-1] ** (252 / len(s)) - 1:+.1%}/an (pire baisse {(cap / cap.cummax() - 1).min():.0%})"


def main() -> None:
    d = yf.download(list(MARKETS.values()), start="1999-12-01", auto_adjust=False, progress=False)
    o, c, adj = d["Open"], d["Close"], d["Adj Close"]
    div = (adj / c) / (adj / c).shift(1)                       # facteur de dividende/split du jour (le dividende est versé « la nuit »)
    night = o / c.shift(1) * div - 1
    day = c / o - 1
    hold = adj.pct_change(fill_method=None)
    md = ["# La nuit contre la journée (ETF, 2000-2026)", "",
          "| Marché | Garder 2016-2026 | NUIT brut 2016-2026 | NUIT 0,05 %/a-r | NUIT 0,10 %/a-r | NUIT 0,05 % 2000-2015 | JOURNÉE 0,05 % 2016-2026 |",
          "|---|---|---|---|---|---|---|"]
    for name, t in MARKETS.items():
        n, j, h = night[t], day[t], hold[t]
        md.append(f"| {name} | {stats(h['2016':])} | {stats(n['2016':])} | {stats(n['2016':] - 0.0005)} | {stats(n['2016':] - 0.001)} | "
                  f"{stats(n[:'2015'] - 0.0005)} | {stats(j['2016':] - 0.0005)} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_nuit_journee_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

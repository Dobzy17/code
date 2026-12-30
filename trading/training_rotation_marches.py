"""Exercice : « aller là où ça monte » — rotation mensuelle vers les marchés les plus forts (momentum relatif + absolu, « dual momentum », Antonacci).
Univers (ETF cotés depuis 1998-2006) : 9 secteurs US, 6 pays (Japon, Allemagne, France, Royaume-Uni, Brésil, Hong Kong), or, obligations US.
Chaque fin de mois : garder les K ETF ayant le plus monté sur L mois, SEULEMENT s'ils ont monté (sinon cash pour leur part).
Exécution le 1er jour du mois suivant ; coût 0,10 % par changement. L réglé sur 2000-2015 (3 / 6 / 12 mois), K fixé à 3, jugé sur 2016-2026.
Usage : python3 trading/training_rotation_marches.py
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import yfinance as yf

ETF = ["XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "EWJ", "EWG", "EWQ", "EWU", "EWZ", "EWH", "GLD", "TLT"]
K, COST = 3, 0.001


def run(px: pd.DataFrame, look: int) -> tuple[pd.Series, pd.DataFrame]:
    m = px.resample("ME").last()
    mom = m / m.shift(look) - 1
    w = pd.DataFrame(0.0, index=m.index, columns=m.columns)
    for t in m.index:
        s = mom.loc[t].dropna()
        top = s[s > 0].nlargest(K)
        w.loc[t, top.index] = 1 / K
    d = px.pct_change(fill_method=None).fillna(0)
    wd = w.reindex(d.index, method="ffill").shift(1).fillna(0)      # poids décidés fin de mois, appliqués à partir du lendemain
    turn = w.diff().abs().sum(axis=1).reindex(d.index).fillna(0).shift(1).fillna(0)
    return (wd * d).sum(axis=1) - turn * COST, w


def stats(s: pd.Series) -> str:
    cap = (1 + s).cumprod()
    return f"{cap.iloc[-1] ** (252 / len(s)) - 1:+.1%}/an, pire baisse {(cap / cap.cummax() - 1).min():.0%}"


def main() -> None:
    px = yf.download(ETF + ["SPY"], start="1999-01-01", auto_adjust=True, progress=False)["Close"].ffill(limit=5)
    spy = px.pop("SPY").pct_change(fill_method=None).fillna(0)
    res = {L: run(px, L) for L in (3, 6, 12)}
    L = max(res, key=lambda k: (1 + res[k][0]["2000":"2015"]).prod())
    s, w = res[L]
    md = ["# Rotation vers les marchés les plus forts (17 ETF : secteurs, pays, or, obligations), 2000-2026", "",
          f"- Durée de mesure retenue sur 2000-2015 : **{L} mois** ; 2000-2015 : {stats(s['2000':'2015'])}.",
          f"- **2016-2026 (hors échantillon) : {stats(s['2016':])}** ; 2026 : {(1 + s['2026']).prod() - 1:+.1%} ; 3 derniers mois : {(1 + s.iloc[-63:]).prod() - 1:+.1%}.",
          "- Autres durées sur 2016-2026 : " + ", ".join(f"{k} mois {stats(res[k][0]['2016':])}" for k in res),
          f"- S&P 500 gardé : 2000-2015 {stats(spy['2000':'2015'])} ; 2016-2026 {stats(spy['2016':])} ; 3 derniers mois {(1 + spy.iloc[-63:]).prod() - 1:+.1%}.",
          f"- Changements de portefeuille par an : {w.diff().abs().sum(axis=1)['2016':].sum() / 2 / 11:.1f} (en part du portefeuille).", "",
          "## Ce que la règle détiendrait ce mois-ci", ""]
    last = w.iloc[-1]
    md.append("- " + (", ".join(f"{t} {v:.0%}" for t, v in last[last > 0].items()) or "rien") +
              (f", cash {1 - last.sum():.0%}" if last.sum() < 0.999 else ""))
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rotation_marches_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

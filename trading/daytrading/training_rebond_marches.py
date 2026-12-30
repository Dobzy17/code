"""Day trading — exercice : la règle du rebond en ordre limité, HORS crypto (actions, indices, matières premières, devises).
Les actions bougent moins que la crypto : la limite est placée à k × ATR (amplitude moyenne des 14 dernières bougies d'1 h) sous la clôture,
au lieu de −4 %. Exécution seulement si le plus bas passe 0,1 ATR SOUS la limite ; revente au marché à l'ouverture 2 bougies après (≈ 2 h).
Variante symétrique « vente à découvert » (mèche vers le haut) testée à part : en réel, seulement avec des produits à effet de levier (à éviter).
Données : Yahoo, bougies d'1 h sur 2 ans (seul historique gratuit). Réglage de k sur la 1re année, jugement sur la 2e (hors échantillon).
Coût par ordre : 0,05 % (actions, ETF, indices, matières premières) ; 0,02 % (devises).
Usage : python3 trading/daytrading/training_rebond_marches.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf

MARKETS = {"S&P 500": "SPY", "Nasdaq 100": "QQQ", "Small caps US": "IWM", "CAC 40": "^FCHI", "DAX": "^GDAXI", "Nikkei": "^N225",
           "Inde": "^NSEI", "Or": "GC=F", "Argent": "SI=F", "Pétrole": "CL=F", "Gaz naturel": "NG=F", "Cuivre": "HG=F",
           "EUR/USD": "EURUSD=X", "USD/JPY": "JPY=X", "Nvidia": "NVDA", "Tesla": "TSLA", "Apple": "AAPL", "Microsoft": "MSFT",
           "Santé US": "XLV", "Énergie US": "XLE", "Semi-conducteurs": "SMH"}
HOLD, PEN = 2, 0.1
KS = (1.5, 2.0, 2.5, 3.0)


def load(t: str) -> pd.DataFrame:
    df = yf.download(t, period="730d", interval="1h", auto_adjust=True, progress=False)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    return df.rename(columns=str.lower)[["open", "high", "low", "close"]].dropna()


def simulate(df: pd.DataFrame, k: float, cost: float, side: int = 1) -> pd.Series:
    """side=1 : achat sur mèche basse ; side=-1 : vente à découvert sur mèche haute."""
    h, l, c, o = (df[x].to_numpy(float) for x in ("high", "low", "close", "open"))
    tr = np.maximum(h - l, np.maximum(abs(h - np.roll(c, 1)), abs(l - np.roll(c, 1))))
    atr = pd.Series(tr).rolling(14).mean().to_numpy()
    out, i, n = {}, 15, len(df)
    while i < n - HOLD - 1:
        a = atr[i]
        if side == 1:
            lim = c[i] - k * a
            hit = l[i + 1] < lim - PEN * a
            entry = min(lim, o[i + 1])
        else:
            lim = c[i] + k * a
            hit = h[i + 1] > lim + PEN * a
            entry = max(lim, o[i + 1])
        if hit:
            j = i + 1 + HOLD
            out[df.index[i + 1]] = side * (o[j] / entry - 1) - 2 * cost
            i = j
        else:
            i += 1
    return pd.Series(out, dtype=float)


def tot(s: pd.Series) -> float:
    return float((1 + s).prod() - 1)


def main() -> None:
    md = ["# Rebond en ordre limité hors crypto (bougies d'1 h, Yahoo, 2 ans)", "",
          "k choisi sur la 1re année parmi 1,5 / 2 / 2,5 / 3 ATR, jugé sur la 2e année. « Gardé » = acheter et garder pendant la 2e année.", "",
          "| Marché | k retenu | Achat : 1re année | Achat : 2e année (trades) | Gain moyen | Découvert : 2e année | Gardé 2e année |",
          "|---|---|---|---|---|---|---|"]
    summary = []
    for name, t in MARKETS.items():
        try:
            df = load(t)
        except Exception as e:
            md.append(f"| {name} | — | données indisponibles ({e}) | | | | |")
            continue
        if len(df) < 500:
            md.append(f"| {name} | — | trop peu de données ({len(df)} bougies) | | | | |")
            continue
        cost = 0.0002 if t.endswith("=X") else 0.0005
        mid = df.index[len(df) // 2]
        tr = {k: simulate(df, k, cost) for k in KS}
        k = max(KS, key=lambda x: tot(tr[x][tr[x].index < mid]))
        a, b = tr[k][tr[k].index < mid], tr[k][tr[k].index >= mid]
        sh = simulate(df, k, cost, -1)
        sb = sh[sh.index >= mid]
        hold = df.close.iloc[-1] / df.close[df.index >= mid].iloc[0] - 1
        summary.append((name, tot(b), len(b)))
        md.append(f"| {name} | {k} | {tot(a):+.1%} | {tot(b):+.1%} ({len(b)}) | {b.mean() if len(b) else 0:+.2%} | {tot(sb):+.1%} | {hold:+.1%} |")
    pos = [s for s in summary if s[1] > 0]
    md += ["", f"Achat sur mèche, 2e année : **{len(pos)} marchés positifs sur {len(summary)}**."]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_marches_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

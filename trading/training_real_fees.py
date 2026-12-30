"""Crypto : rejouer le portefeuille du robot (70 % ACWI + 30 % BTC/ETH, SMA150 ±3 %) avec des frais RÉALISTES
(leçon 71 : 0,25 % à 0,48 % par aller simple sur Kraken Pro ; 1 % + écart avec l'achat « simple » de l'application).
Usage : python3 trading/training_real_fees.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import backtest as bt
import strategies as st
from data import clean_spikes, load_prices
from research import daily


def main():
    raw, _ = clean_spikes(load_prices(["ACWI", "BTC-USD", "ETH-USD"], start="2014-01-01"))
    p = daily(raw).loc["2017-11-09":].dropna()
    w = st.trend_band(p[["BTC-USD", "ETH-USD"]], 150, 0.03) * 0.30
    w["ACWI"] = 0.70
    w = w[p.columns]
    md = ["# Le robot avec des frais réalistes", "", "| Frais par aller simple | Situation | 2018-07 → 2020 | 2021+ | ×capital depuis 2018-07 |", "|---|---|---|---|---|"]
    for bps, lab in ((20, "hypothèse des backtests"), (25, "Kraken Pro, bas"), (40, "Kraken Pro, haut"), (48, "Pro + sortie vers EURC"),
                     (110, "achat « simple » de l'application")):
        eq = bt.run(p, w, cost_bps=bps)
        a, b, f = eq["2018-07-01":"2020-12-31"], eq["2021-01-01":], eq["2018-07-01":]
        ma, mb = bt.metrics(a / a.iloc[0]), bt.metrics(b / b.iloc[0])
        md.append(f"| {bps / 100:.2f} % | {lab} | {ma['rendement_annuel']:+.1%} | {mb['rendement_annuel']:+.1%} | ×{f.iloc[-1] / f.iloc[0]:.2f} |")
    md += ["", "_Approximation : le calcul garde 70 % d'ETF en continu sans facturer ce rééquilibrage ; seuls les entrées et sorties crypto paient des frais._"]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_real_fees_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

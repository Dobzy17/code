"""Crypto : quelle part du portefeuille donner au satellite BTC/ETH (avec la règle de tendance) ? 0 à 50 %, le reste en ACWI.
Usage : python3 trading/training_crypto_size.py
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
    c = ["BTC-USD", "ETH-USD"]
    trend = st.trend_band(p[c], 150, 0.03)
    md = ["# Taille de la part crypto (avec règle de tendance), le reste en ETF monde", "",
          "| Part crypto | 2018-07 → 2020 | 2021+ | Perte max 2018-07+ | Sharpe 2021+ | Pire année |", "|---|---|---|---|---|---|"]
    for share in (0.0, 0.10, 0.20, 0.30, 0.40, 0.50):
        w = trend * share
        w["ACWI"] = 1 - share
        eq = bt.run(p, w[p.columns])
        a, b, f = eq["2018-07-01":"2020-12-31"], eq["2021-01-01":], eq["2018-07-01":]
        ma, mb, mf = bt.metrics(a / a.iloc[0]), bt.metrics(b / b.iloc[0]), bt.metrics(f / f.iloc[0])
        yr = f.resample("YE").last().pct_change().dropna()
        md.append(f"| {share:.0%} | {ma['rendement_annuel']:+.1%} | {mb['rendement_annuel']:+.1%} | {mf['perte_max']:.0%} | "
                  f"{mb['sharpe']:.2f} | {yr.min():+.0%} ({yr.idxmin().year}) |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_crypto_size_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

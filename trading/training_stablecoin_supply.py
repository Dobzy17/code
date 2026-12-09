"""Hors marché (INDICATIF : 1 an de données seulement, limite de l'API gratuite de CoinGecko) :
la création nette de stablecoins (USDT + USDC, capitalisation) sur 30 jours précède-t-elle la performance de BTC sur les 30 jours suivants ?
Usage : python3 trading/training_stablecoin_supply.py
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import requests


def caps(coin: str) -> pd.Series:
    js = requests.get(f"https://api.coingecko.com/api/v3/coins/{coin}/market_chart",
                      params={"vs_currency": "usd", "days": 365, "interval": "daily"}, timeout=60).json()
    s = pd.Series({pd.to_datetime(t, unit="ms").normalize(): v for t, v in js["market_caps"]})
    return s[~s.index.duplicated()]


def main():
    supply = caps("tether") + caps("usd-coin")
    btc = caps("bitcoin")                     # capitalisation ≈ prix × offre (l'offre de BTC bouge très peu)
    d = pd.DataFrame({"supply": supply, "btc": btc}).dropna()
    d["flux_30j"] = d.supply / d.supply.shift(30) - 1
    d["btc_fwd_30j"] = d.btc.shift(-30) / d.btc - 1
    x = d.dropna()
    q = pd.qcut(x.flux_30j, 3, labels=["création faible", "moyenne", "forte"])
    md = ["# Création de stablecoins et BTC (INDICATIF : 1 an de données)", "",
          f"Période : {d.index[0].date()} → {d.index[-1].date()}. Offre USDT+USDC : {d.supply.iloc[0] / 1e9:,.0f} → {d.supply.iloc[-1] / 1e9:,.0f} milliards $.", "",
          "| Création de stablecoins sur 30 j | Jours | BTC les 30 j suivants (moyenne) |", "|---|---|---|"]
    for g in q.cat.categories:
        md.append(f"| {g} | {int((q == g).sum())} | {x.btc_fwd_30j[q == g].mean():+.1%} |")
    md.append(f"\nCorrélation : {x.flux_30j.corr(x.btc_fwd_30j):+.2f} (sur environ 300 jours qui se chevauchent : environ 10 cas indépendants seulement). "
              f"Création des 30 derniers jours : {d.flux_30j.iloc[-1]:+.1%}.")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_stablecoin_supply_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

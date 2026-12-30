"""Crypto : les coûts réels d'un ordre sur Kraken (paires en euros), d'après les données PUBLIQUES :
écart achat/vente et glissement
mesurés dans le carnet d'ordres (endpoint Depth) pour des ordres de 75 à 500 €.
Usage : python3 trading/training_kraken_costs.py
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import requests

PAIRS = {"BTC/EUR": "XBTEUR", "ETH/EUR": "ETHEUR", "BTC/USDC": "XBTUSDC", "ETH/USDC": "ETHUSDC", "BTC/EURC": "XBTEURC", "USDC/EUR": "USDCEUR", "EURC/EUR": "EURCEUR"}
API = "https://api.kraken.com/0/public"


def get(path, **params):
    js = requests.get(f"{API}/{path}", params=params, timeout=30).json()
    if js.get("error"):
        raise RuntimeError(js["error"])
    return next(iter(js["result"].values()))


def market_cost(asks, eur):
    """Prix moyen payé pour acheter `eur` euros au marché, comparé au meilleur prix vendeur."""
    left, qty = eur, 0.0
    for price, vol, _ in asks:
        price, vol = float(price), float(vol)
        take = min(left, price * vol)
        qty += take / price
        left -= take
        if left <= 1e-9:
            break
    return (eur / qty) / float(asks[0][0]) - 1 if left <= 1e-9 else float("nan")


def main():
    md = [f"# Coûts réels Kraken (données publiques du {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC)", "",
          "| Paire | Écart achat/vente | Glissement 75 € | 250 € | 500 € | Coût d'un aller simple à 250 € si frais 0,25 % | si frais 0,40 % |",
          "|---|---|---|---|---|---|---|"]
    for lab, pair in PAIRS.items():
        try:
            book = get("Depth", pair=pair, count=100)
            bid, ask = float(book["bids"][0][0]), float(book["asks"][0][0])
            spread = (ask - bid) / ((ask + bid) / 2)
            slip = {e: market_cost(book["asks"], e) for e in (75, 250, 500)}
            base = spread / 2 + slip[250]
            md.append(f"| {lab} | {spread:.3%} | {slip[75]:.3%} | {slip[250]:.3%} | {slip[500]:.3%} | **{0.0025 + base:.2%}** | **{0.004 + base:.2%}** |")
        except Exception as e:
            md.append(f"| {lab} | indisponible ({type(e).__name__}: {e}) | | | | | |")
    md += ["", "Backtests : 0,20 % par aller simple. Un ordre à cours limité (« maker ») paie les frais maker et évite l'écart achat/vente, "
           "mais il peut ne pas être exécuté tout de suite.",
           "_L'API publique ne publie pas les frais (champ vide) : 0,25 % et 0,40 % sont des hypothèses encadrant les chiffres des sources tierces "
           "(0,16 % à 0,40 % sur Kraken Pro) ; la grille officielle sur kraken.com fait foi. L'achat « simple » de l'application coûte nettement plus (environ 1 % + écart)._"]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_kraken_costs_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

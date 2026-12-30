"""Mesure de l'écart achat/vente et de la profondeur du carnet public de Revolut X (sans clé, lecture seule).
API officielle : GET https://revx.revolut.com/api/2.0/public/order-book/{symbole}. Le résultat est ajouté à revolutx_carnet.csv à chaque lancement
(une mesure ponctuelle ne suffit pas : l'écart s'élargit pendant les chutes, justement quand le rebond achète).
Usage : python3 trading/daytrading/revolutx_carnet.py
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import requests

API = "https://revx.revolut.com/api/2.0/public/order-book/{}"
OUT = Path(__file__).parent / "revolutx_carnet.csv"


def mesure(symbol: str, montant_eur: float = 250.0) -> dict:
    d = requests.get(API.format(symbol), params={"limit": 50}, timeout=20).json()["data"]
    asks = sorted(((float(x["price"]), float(x["quantity"])) for x in d["asks"]))
    bids = sorted(((float(x["price"]), float(x["quantity"])) for x in d["bids"]), reverse=True)
    best_ask, best_bid = asks[0][0], bids[0][0]
    mid = (best_ask + best_bid) / 2
    reste, cout = montant_eur, 0.0                               # achat au marché de 250 € : prix moyen payé
    for p, q in asks:
        v = min(reste, p * q)
        cout += v / p
        reste -= v
        if reste <= 0:
            break
    prix_moyen = montant_eur / cout if reste <= 0 else float("nan")
    return {"heure": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"), "symbole": symbol, "ecart": (best_ask - best_bid) / mid,
            "glissement_250eur": prix_moyen / mid - 1, "profondeur_1pct_eur": sum(p * q for p, q in asks if p <= mid * 1.01)}


def main() -> None:
    rows = [mesure(s) for s in ("BTC-EUR", "ETH-EUR")]
    new = not OUT.exists()
    with OUT.open("a") as f:
        if new:
            f.write("heure,symbole,ecart,glissement_250eur,profondeur_1pct_eur\n")
        for r in rows:
            f.write(f"{r['heure']},{r['symbole']},{r['ecart']:.6f},{r['glissement_250eur']:.6f},{r['profondeur_1pct_eur']:.0f}\n")
    for r in rows:
        print(f"{r['symbole']} : écart {r['ecart']:.4%}, coût d'un achat au marché de 250 € vs prix médian {r['glissement_250eur']:.4%}, "
              f"profondeur à 1 % : {r['profondeur_1pct_eur']:,.0f} €")


if __name__ == "__main__":
    main()

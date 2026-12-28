"""ARGENT FICTIF — rebond sous le plus haut de la dernière heure (leçons 161-162). RÈGLES FIGÉES le 28/12/2026. NE PAS MODIFIER.
Capital fictif 10 000 $ : moitié BTC, moitié ETH (prix Binance en USDT), bougies de 15 min, coûts de Revolut X (plateforme visée pour le réel).
- À chaque clôture de 15 min sans position : ordre d'achat LIMITÉ 6 % sous la plus haute clôture des 4 dernières bougies (1 h), valable pour la bougie suivante.
- Exécution comptée seulement si le plus bas passe 0,2 % SOUS la limite. Prix d'achat = la limite (ou l'ouverture si déjà en dessous). Frais d'achat 0 % (maker Revolut X).
- Revente au marché à l'ouverture de la bougie située 2 h après l'achat : 0,09 % de frais + 0,03 % d'écart.
- Chaque nuit, la simulation est rejouée depuis le 29/12/2026 sur toutes les bougies terminées.
Usage : python3 trading/daytrading/rebond_plushaut_fictif.py
"""
from __future__ import annotations

import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies

START = date(2026, 12, 29)
SYMBOLS, DROP, WINDOW, PENETRATION, HOLD = ("BTCUSDT", "ETHUSDT"), 0.06, 4, 0.002, 8
MAKER, EXIT_COST = 0.0, 0.0012
CAPITAL = 10_000.0
HERE = Path(__file__).parent


def simulate(df: pd.DataFrame) -> list[dict]:
    lo, opn = df.low.to_numpy(float), df.open.to_numpy(float)
    ref = df.close.rolling(WINDOW).max().to_numpy(float)
    trades, i, n = [], WINDOW - 1, len(df)
    while i < n - HOLD - 1:
        limit = ref[i] * (1 - DROP)
        if lo[i + 1] < limit * (1 - PENETRATION):
            entry, j = min(limit, opn[i + 1]), i + 1 + HOLD
            trades.append({"achat": df.index[i + 1], "prix_achat": entry, "vente": df.index[j], "prix_vente": opn[j],
                           "rendement": opn[j] / entry * (1 - MAKER) * (1 - EXIT_COST) - 1})
            i = j
        else:
            i += 1
    return trades


def main() -> None:
    end = date.today()
    rows = []
    for sym in SYMBOLS:
        df = bougies(sym, "15m", (START - timedelta(days=1)).isoformat(), end.isoformat())
        df = df[df.index < pd.Timestamp(end)]
        for t in simulate(df):
            if t["achat"] >= pd.Timestamp(START):
                rows.append({"actif": sym[:3], **t})
    trades = pd.DataFrame(rows).sort_values("achat") if rows else pd.DataFrame(
        columns=["actif", "achat", "prix_achat", "vente", "prix_vente", "rendement"])
    trades.to_csv(HERE / "rebond_plushaut_trades.csv", index=False)
    cap = {s[:3]: CAPITAL / 2 for s in SYMBOLS}
    for _, t in trades.iterrows():
        cap[t.actif] *= 1 + t.rendement
    total = sum(cap.values())
    line = (f"Rebond plus-haut-1h fictif (depuis le {START.strftime('%d/%m/%Y')}) : {len(trades)} trade(s), capital {total:,.2f} $ "
            f"({total / CAPITAL - 1:+.2%}) — BTC {cap['BTC']:,.2f} $, ETH {cap['ETH']:,.2f} $.")
    (HERE / "rebond_plushaut_etat.md").write_text(line + "\n")
    print(line)


if __name__ == "__main__":
    main()

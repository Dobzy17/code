"""ARGENT FICTIF — rebond en ordre limité (leçon 120). RÈGLES FIGÉES le 17/12/2026, accord de l'utilisateur (« fais »). NE PAS MODIFIER.
Capital fictif 10 000 $ : moitié BTC/USDT, moitié ETH/USDT (Binance), bougies de 15 min.
- À chaque clôture de 15 min sans position : ordre d'achat LIMITÉ 4 % sous cette clôture, valable pour la bougie suivante.
- Exécution comptée seulement si le plus bas de la bougie passe 0,2 % SOUS la limite (prudence : toucher la limite ne suffit pas).
  Prix d'achat = la limite (ou l'ouverture si elle est déjà en dessous). Frais d'achat 0,10 % (maker, palier de base Binance).
- Revente au marché à l'ouverture de la bougie située 2 h après l'achat. Frais 0,10 % + 0,01 % d'écart.
- Chaque nuit, la simulation est rejouée depuis le 18/12/2026 sur toutes les bougies terminées (règles fixes, résultat reproductible).
Usage : python3 trading/daytrading/rebond_fictif.py
"""
from __future__ import annotations

import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies

START = date(2026, 12, 18)
SYMBOLS, DROP, PENETRATION, HOLD = ("BTCUSDT", "ETHUSDT"), 0.04, 0.002, 8
MAKER, TAKER_EXIT = 0.001, 0.0011
CAPITAL = 10_000.0
HERE = Path(__file__).parent


def simulate(df: pd.DataFrame) -> list[dict]:
    lo, opn, close = df.low.values, df.open.values, df.close.values
    trades, i, n = [], 0, len(df)
    while i < n - HOLD - 1:
        limit = close[i] * (1 - DROP)
        if lo[i + 1] < limit * (1 - PENETRATION):
            entry = min(limit, opn[i + 1])
            j = i + 1 + HOLD                                  # bougie de sortie (vente à son ouverture)
            ret = opn[j] / entry * (1 - MAKER) * (1 - TAKER_EXIT) - 1
            trades.append({"achat": df.index[i + 1], "prix_achat": entry, "vente": df.index[j], "prix_vente": opn[j], "rendement": ret})
            i = j
        else:
            i += 1
    return trades


def main() -> None:
    end = date.today()                                        # bougies terminées jusqu'à hier soir
    rows = []
    for sym in SYMBOLS:
        df = bougies(sym, "15m", (START - timedelta(days=1)).isoformat(), end.isoformat())
        df = df[df.index < pd.Timestamp(end)]
        for t in simulate(df):
            if t["achat"] >= pd.Timestamp(START):
                rows.append({"actif": sym[:3], **t})
    trades = pd.DataFrame(rows).sort_values("achat") if rows else pd.DataFrame(
        columns=["actif", "achat", "prix_achat", "vente", "prix_vente", "rendement"])
    trades.to_csv(HERE / "rebond_fictif_trades.csv", index=False)
    cap = {s[:3]: CAPITAL / 2 for s in SYMBOLS}
    for _, t in trades.iterrows():
        cap[t.actif] *= 1 + t.rendement
    total = sum(cap.values())
    line = (f"Rebond fictif (depuis le {START.strftime('%d/%m/%Y')}) : {len(trades)} trade(s), capital {total:,.2f} $ "
            f"({total / CAPITAL - 1:+.2%}) — BTC {cap['BTC']:,.2f} $, ETH {cap['ETH']:,.2f} $.")
    (HERE / "rebond_fictif_etat.md").write_text(line + "\n")
    print(line)


if __name__ == "__main__":
    main()

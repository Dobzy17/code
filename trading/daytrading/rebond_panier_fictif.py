"""ARGENT FICTIF — rebond en ordre limité sur un PANIER de 5 cryptos (leçons 125-126). RÈGLES FIGÉES le 18/12/2026 (« feu vert pour tout »). NE PAS MODIFIER.
Capital fictif 10 000 $ réparti à parts égales : SOL, BNB, XRP, DOGE, ADA (paires USDT de Binance, bougies de 15 min).
Les 5 actifs testés sont TOUS gardés (DOGE compris, perdant en 2024-2026) : retirer le perdant après coup serait choisir sur le passé.
- Règle identique à rebond_fictif.py : ordre limité 4 % sous la clôture de 15 min, exécution seulement si le plus bas passe 0,2 % sous la limite,
  revente au marché 2 h après, frais 0,10 % à l'achat et 0,11 % à la revente.
- Garde-fou anti-effondrement : pas d'achat sur un actif qui a perdu plus de 35 % en 7 jours (LUNA en mai 2022 : −28 % → +142 % avec ce filtre ;
  aucun effet sur BTC, ETH et les 5 actifs du panier en 2024-2026). Il ne protège PAS d'une fraude (FTT, novembre 2022 : −60 %) :
  c'est pour cela que le capital est réparti sur 5 actifs (un effondrement total coûte au plus environ 1/5 du panier).
- Rejoué chaque nuit depuis le 19/12/2026 sur toutes les bougies terminées.
Usage : python3 trading/daytrading/rebond_panier_fictif.py
"""
from __future__ import annotations

import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies

START = date(2026, 12, 19)
SYMBOLS = ("SOLUSDT", "BNBUSDT", "XRPUSDT", "DOGEUSDT", "ADAUSDT")
DROP, PENETRATION, HOLD, CRASH_7D = 0.04, 0.002, 8, 0.35
MAKER, TAKER_EXIT = 0.001, 0.0011
CAPITAL = 10_000.0
BARS_7D = 7 * 24 * 4
HERE = Path(__file__).parent


def simulate(df: pd.DataFrame) -> list[dict]:
    lo, opn, close = df.low.to_numpy(float), df.open.to_numpy(float), df.close.to_numpy(float)
    past = df.close.shift(BARS_7D).to_numpy(float)
    trades, i, n = [], 0, len(df)
    while i < n - HOLD - 1:
        if past[i] == past[i] and close[i] / past[i] - 1 < -CRASH_7D:   # effondrement en cours : on n'achète pas
            i += 1
            continue
        limit = close[i] * (1 - DROP)
        if lo[i + 1] < limit * (1 - PENETRATION):
            entry, j = min(limit, opn[i + 1]), i + 1 + HOLD
            trades.append({"achat": df.index[i + 1], "prix_achat": entry, "vente": df.index[j], "prix_vente": opn[j],
                           "rendement": opn[j] / entry * (1 - MAKER) * (1 - TAKER_EXIT) - 1})
            i = j
        else:
            i += 1
    return trades


def main() -> None:
    end = date.today()
    rows = []
    for sym in SYMBOLS:
        df = bougies(sym, "15m", (START - timedelta(days=8)).isoformat(), end.isoformat())   # 7 jours d'historique pour le garde-fou
        df = df[df.index < pd.Timestamp(end)]
        rows += [{"actif": sym[:-4], **t} for t in simulate(df) if t["achat"] >= pd.Timestamp(START)]
    trades = pd.DataFrame(rows).sort_values("achat") if rows else pd.DataFrame(
        columns=["actif", "achat", "prix_achat", "vente", "prix_vente", "rendement"])
    trades.to_csv(HERE / "rebond_panier_trades.csv", index=False)
    cap = {s[:-4]: CAPITAL / len(SYMBOLS) for s in SYMBOLS}
    for _, t in trades.iterrows():
        cap[t.actif] *= 1 + t.rendement
    total = sum(cap.values())
    line = (f"Rebond panier fictif (depuis le {START.strftime('%d/%m/%Y')}) : {len(trades)} trade(s), capital {total:,.2f} $ "
            f"({total / CAPITAL - 1:+.2%}) — " + ", ".join(f"{k} {v:,.0f} $" for k, v in cap.items()) + ".")
    (HERE / "rebond_panier_etat.md").write_text(line + "\n")
    print(line)


if __name__ == "__main__":
    main()

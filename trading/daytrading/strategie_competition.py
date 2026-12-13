"""STRATÉGIE DE COMPÉTITION — FIGÉE le 13/12/2026 (avant le début de l'épreuve, le lundi 14/12). NE PAS MODIFIER.
Retour au VWAP de la journée sur BTC/USDT (Binance), bougies de 15 min :
  achat quand la clôture tombe à 2 écarts-types sous le VWAP du jour (journée UTC) ;
  revente au retour au VWAP, ou à l'ouverture de la première bougie du jour suivant (jamais de position d'un jour sur l'autre) ;
  frais 0,10 % + 0,01 % de demi-écart par ordre ; 100 % du capital ; pas de vente à découvert ; pas d'effet de levier.
Choisie d'après les leçons 104 et 105 : positive après frais sur 2018-2023 (+1,1 %/an) et 2024-2026 (+7,1 %/an), perte max −6 %,
mais très peu de trades (environ 8 allers-retours par an) : il est probable qu'elle ne trade que 0 à 2 fois pendant les 4 semaines.
Usage : python3 trading/daytrading/strategie_competition.py   → rejoue les jours manquants depuis le 14/12/2026 et met à jour le journal
"""
from __future__ import annotations

import csv
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.moteur import backtest
from daytrading.training_vwap import vwap_decisions

SYMBOL, INTERVAL, K = "BTCUSDT", "15m", 2.0
START, END = date(2026, 12, 14), date(2027, 1, 10)
JOURNAL = Path(__file__).parent / "competition_journal.csv"
FIELDS = ["date", "ordres", "rendement_jour", "capital", "btc_garde_jour", "btc_garde_capital"]


def replay_day(day: date) -> dict:
    """Rejoue UNE journée UTC avec 4 jours d'historique pour la volatilité (aucune donnée après la journée n'est utilisée)."""
    df = bougies(SYMBOL, INTERVAL, (day - timedelta(days=6)).isoformat(), (day + timedelta(days=1)).isoformat())
    df = df[df.index < pd.Timestamp(day + timedelta(days=1)) + pd.Timedelta(minutes=15)]
    res = backtest(df, vwap_decisions(df, K))
    d = res[(res.index >= pd.Timestamp(day)) & (res.index < pd.Timestamp(day + timedelta(days=1)) + pd.Timedelta(minutes=15))]
    px = df.close[(df.index >= pd.Timestamp(day) - pd.Timedelta(minutes=15)) & (df.index < pd.Timestamp(day + timedelta(days=1)))]
    return {"ordres": int(d.ordres.sum()), "rendement_jour": float((1 + d.rendement).prod() - 1),
            "btc_garde_jour": float(px.iloc[-1] / px.iloc[0] - 1)}


def main():
    rows = list(csv.DictReader(JOURNAL.open())) if JOURNAL.exists() else []
    done = {r["date"] for r in rows}
    cap = float(rows[-1]["capital"]) if rows else 10_000.0
    bh = float(rows[-1]["btc_garde_capital"]) if rows else 10_000.0
    day = START
    yesterday = date.today() - timedelta(days=1)
    while day <= min(END, yesterday):
        if day.isoformat() not in done:
            r = replay_day(day)
            cap *= 1 + r["rendement_jour"]
            bh *= 1 + r["btc_garde_jour"]
            rows.append({"date": day.isoformat(), "ordres": r["ordres"], "rendement_jour": f"{r['rendement_jour']:.6f}",
                         "capital": f"{cap:.2f}", "btc_garde_jour": f"{r['btc_garde_jour']:.6f}", "btc_garde_capital": f"{bh:.2f}"})
        day += timedelta(days=1)
    with JOURNAL.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    if rows:
        print(f"Compétition au {rows[-1]['date']} : capital {float(rows[-1]['capital']):,.2f} $ "
              f"(BTC gardé {float(rows[-1]['btc_garde_capital']):,.2f} $), ordres {sum(int(r['ordres']) for r in rows)}.")
    else:
        print("Compétition : pas encore commencée (départ le 14/12/2026).")


if __name__ == "__main__":
    main()

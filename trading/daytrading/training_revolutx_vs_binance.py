"""Day trading — exercice : les prix de Revolut X suivent-ils ceux de Binance pendant les chutes brèves ? (le rebond a été testé sur les prix Binance)
Bougies de 15 min de décembre 2026 (historique public de Revolut X), BTC-EUR / ETH-EUR contre BTCUSDT / ETHUSDT.
Mesure par bougie : creux = plus bas / clôture précédente − 1, sur chaque plateforme (en % : la conversion EUR/USD ne joue pas).
Usage : python3 trading/daytrading/training_revolutx_vs_binance.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.revolutx_bougies import bougies_revolutx


def main() -> None:
    md = ["# Revolut X contre Binance : profondeur des creux de 15 min (décembre 2026)", "",
          "| Actif | Bougies | Corrélation des creux | Écart médian (Revolut − Binance) | 10 plus gros creux Binance : creux moyen Binance / Revolut X | Pire creux Binance / Revolut X |",
          "|---|---|---|---|---|---|"]
    for a in ("BTC", "ETH"):
        rx = bougies_revolutx(f"{a}-EUR", 15)
        bn = bougies(f"{a}USDT", "15m", str(rx.index.min().date()), "2026-12-30")
        j = pd.DataFrame({"rx": rx.low / rx.close.shift(1) - 1, "bn": bn.low / bn.close.shift(1) - 1}).dropna()
        top = j.nsmallest(10, "bn")
        w = j.bn.idxmin()
        md.append(f"| {a} | {len(j)} | {j.rx.corr(j.bn):.2f} | {(j.rx - j.bn).median():+.3%} | {top.bn.mean():+.2%} / {top.rx.mean():+.2%} | "
                  f"{j.bn.min():+.2%} / {j.rx[w]:+.2%} ({w:%d/%m %H:%M}) |")
    md.append("\nLecture : si Revolut X creuse autant que Binance pendant les chutes, les ordres limités testés sur Binance auraient aussi été servis sur Revolut X.")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_revolutx_vs_binance_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

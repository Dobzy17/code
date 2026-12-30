"""Day trading — exercice : rebond à −4 % (BTC, ETH) avec les frais des plateformes RÉELLEMENT accessibles en France (agrément MiCA).
Binance est fermé aux résidents français depuis le 1er juillet 2026 (pas d'agrément MiCA, radié par l'AMF le 2 juillet 2026).
Frais d'entrée de gamme (maker / taker), sources secondaires du 22/12/2026 sauf Kraken (officiel), À VÉRIFIER sur les pages officielles :
Revolut X 0,00/0,09 ; Bitvavo 0,15/0,25 ; OKX EU 0,20/0,35 ; Bitpanda Fusion 0,25/0,25 ; Bybit EU 0,25/0,25 ; Bitstamp 0,30/0,40 ; Kraken Pro 0,40/0,80.
Entrée en ordre limité (maker), sortie au marché (taker) : la sortie limitée réaliste fait moins bien (leçon 141). Prix Binance (seul historique gratuit).
Usage : python3 trading/daytrading/training_rebond_france.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.rebond_fictif import simulate

FRANCE = {"Revolut X": (0.0, 0.0009), "Bitvavo": (0.0015, 0.0025), "OKX EU": (0.002, 0.0035), "Bitpanda Fusion": (0.0025, 0.0025),
          "Bybit EU": (0.0025, 0.0025), "Bitstamp": (0.003, 0.004), "Kraken Pro": (0.004, 0.008)}


def main() -> None:
    raw = {}
    for s in ("BTCUSDT", "ETHUSDT"):
        t = pd.DataFrame(simulate(bougies(s, "15m", "2018-01-01", "2026-12-19")))
        raw[s] = pd.Series((t.prix_vente / t.prix_achat).values, index=t.achat)
    md = ["# Rebond à −4 % avec les plateformes accessibles en France", "",
          "| Plateforme (maker/taker) | Aller-retour | BTC 2018-23 | BTC 2024-26 | ETH 2018-23 | ETH 2024-26 | Gain moyen par trade 2024-26 |",
          "|---|---|---|---|---|---|---|"]
    for name, (mk, tk) in FRANCE.items():
        cells, allr = [], []
        for s, g in raw.items():
            r = g * (1 - mk) * (1 - tk) - 1
            allr += list(r[r.index >= "2024"])
            cells += [f"{(1 + r[r.index < '2024']).prod() - 1:+.0%}", f"{(1 + r[r.index >= '2024']).prod() - 1:+.0%}"]
        md.append(f"| {name} ({mk:.2%}/{tk:.2%}) | {mk + tk:.2%} | " + " | ".join(cells) + f" | {pd.Series(allr).mean():+.2%} |")
    for s, g in raw.items():
        r = g - 1
        be = r[r.index >= "2024"].mean()
        md.append(f"\n{s[:3]} : gain moyen BRUT par trade 2024-2026 {be:+.2%} → frais aller-retour maximum supportables ≈ {be:.2%}.")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_france_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

"""Bougies publiques de Revolut X (lecture seule, sans clé) : GET https://revx.revolut.com/api/1.0/public/candles/{paire}?interval=…&since=…&until=…
(point d'accès trouvé dans la définition libre de la bibliothèque ccxt). L'historique servi est court (quelques semaines) :
chaque nuit, les bougies de 15 min et 1 min sont ajoutées au cache cache/revolutx_{paire}_{intervalle}.csv pour constituer un historique.
Usage : python3 trading/daytrading/revolutx_bougies.py
"""
from __future__ import annotations

import time
from pathlib import Path

import pandas as pd
import requests

URL = "https://revx.revolut.com/api/1.0/public/candles/{}"
CACHE = Path(__file__).parent / "cache"


def telecharger(pair: str, interval: int, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    rows, t, pas = [], int(start.timestamp() * 1000), interval * 60_000 * 500
    stop = int(end.timestamp() * 1000)
    while t < stop:
        j = requests.get(URL.format(pair), params={"interval": interval, "since": t, "until": min(t + pas, stop)}, timeout=30).json()
        rows += j.get("data", [])
        t += pas
        time.sleep(0.3)
    if not rows:
        return pd.DataFrame(columns=["open", "high", "low", "close", "volume"])
    df = pd.DataFrame(rows).drop_duplicates("start")
    df.index = pd.to_datetime(df.pop("start"), unit="ms")
    return df.astype(float).sort_index()


def bougies_revolutx(pair: str, interval: int, jours: int = 40) -> pd.DataFrame:
    f = CACHE / f"revolutx_{pair}_{interval}m.csv"
    old = pd.read_csv(f, index_col=0, parse_dates=True) if f.exists() else None
    end = pd.Timestamp.now("UTC").tz_localize(None).floor("min")
    new = telecharger(pair, interval, end - pd.Timedelta(days=jours), end)
    df = new if old is None else pd.concat([old, new])
    df = df[~df.index.duplicated(keep="last")].sort_index()
    CACHE.mkdir(exist_ok=True)
    df.to_csv(f)
    return df


if __name__ == "__main__":
    for p in ("BTC-EUR", "ETH-EUR"):
        for iv in (15, 1):
            d = bougies_revolutx(p, iv, 40 if iv == 15 else 10)
            print(p, f"{iv} min", len(d), d.index.min() if len(d) else None, d.index.max() if len(d) else None)

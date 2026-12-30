"""Bougies intraday gratuites de Binance (data-api.binance.vision), avec cache local et contrôles de qualité.
Usage : from daytrading.donnees import bougies ; df = bougies("BTCUSDT", "5m", "2024-01-01", "2024-12-31")
"""
from __future__ import annotations

import time
from pathlib import Path

import pandas as pd
import requests

CACHE = Path(__file__).parent / "cache"
API = "https://data-api.binance.vision/api/v3/klines"
STEP = {"1m": 60_000, "5m": 300_000, "15m": 900_000, "1h": 3_600_000}


def _fetch(symbol: str, interval: str, start_ms: int, end_ms: int) -> list:
    rows, cur = [], start_ms
    while cur < end_ms:
        for attempt in range(4):
            try:
                r = requests.get(API, params={"symbol": symbol, "interval": interval, "startTime": cur, "endTime": end_ms,
                                              "limit": 1000}, timeout=30)
                r.raise_for_status()
                batch = r.json()
                break
            except Exception:
                time.sleep(2 ** attempt)
        else:
            raise RuntimeError(f"Binance injoignable pour {symbol} {interval}")
        if not batch:
            break
        rows += batch
        cur = batch[-1][0] + STEP[interval]
    return rows


def bougies(symbol: str, interval: str, start: str, end: str) -> pd.DataFrame:
    """OHLCV indexé par l'heure d'OUVERTURE de la bougie (UTC). Mis en cache par mois."""
    CACHE.mkdir(exist_ok=True)
    frames = []
    for month in pd.period_range(start, end, freq="M"):
        f = CACHE / f"{symbol}_{interval}_{month}.csv.gz"
        done = month < pd.Timestamp.utcnow().tz_localize(None).to_period("M")
        if f.exists() and done:
            frames.append(pd.read_csv(f, index_col=0, parse_dates=True))
            continue
        a = int(month.start_time.timestamp() * 1000)
        b = int((month.end_time.floor("s")).timestamp() * 1000)
        rows = _fetch(symbol, interval, a, b)
        df = pd.DataFrame([r[:6] for r in rows], columns=["t", "open", "high", "low", "close", "volume"])
        df.index = pd.to_datetime(df.pop("t"), unit="ms")
        df = df.astype(float)
        if done:
            df.to_csv(f)
        frames.append(df)
    out = pd.concat(frames).loc[start:end]
    return out[~out.index.duplicated()].sort_index()


def controle(df: pd.DataFrame, interval: str) -> dict:
    """Trous dans la série et bougies aberrantes (variation > 20 % en une bougie)."""
    expected = pd.date_range(df.index[0], df.index[-1], freq=pd.Timedelta(milliseconds=STEP[interval]))
    gaps = len(expected) - len(df)
    jumps = int((df.close.pct_change().abs() > 0.20).sum())
    return {"bougies": len(df), "manquantes": gaps, "sauts_suspects": jumps}

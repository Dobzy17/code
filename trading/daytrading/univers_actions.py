"""Univers d'actions américaines (Nasdaq + NYSE, listes publiques sur GitHub « datasets ») et bougies JOURNALIÈRES Yahoo depuis 2016, mises en cache.
ATTENTION biais du survivant : ce sont les actions COTÉES AUJOURD'HUI ; celles qui ont fait faillite ou ont été retirées manquent.
Usage : from daytrading.univers_actions import journalier ; o, h, l, c, v = journalier()
"""
from __future__ import annotations

import io
from pathlib import Path

import pandas as pd
import requests
import yfinance as yf

CACHE = Path(__file__).parent / "cache" / "actions_us_jour.pkl"
SRC = "https://raw.githubusercontent.com/datasets/"


def symboles() -> list[str]:
    nq = pd.read_csv(io.StringIO(requests.get(SRC + "nasdaq-listings/main/data/nasdaq-listed-symbols.csv", timeout=30).text))
    ny = pd.read_csv(io.StringIO(requests.get(SRC + "nyse-other-listings/main/data/nyse-listed.csv", timeout=30).text))
    nq = nq[(nq.get("ETF", "N") == "N") & (nq.get("Test Issue", "N") == "N")]
    bad = ("Warrant", "Unit", "Right", "Preferred", "Notes", "Depositary Share")
    nq = nq[~nq["Security Name"].fillna("").str.contains("|".join(bad))]
    syms = list(nq.Symbol.dropna()) + list(ny["ACT Symbol"].dropna())
    return sorted({s.replace(".", "-") for s in syms if s.isascii() and "$" not in s and len(s) <= 5})


def journalier(start: str = "2016-01-01", refresh: bool = False):
    if CACHE.exists() and not refresh:
        return pd.read_pickle(CACHE)
    syms, parts = symboles(), []
    for i in range(0, len(syms), 200):
        d = yf.download(syms[i:i + 200], start=start, auto_adjust=True, progress=False, threads=True)
        if len(d):
            parts.append(d[["Open", "High", "Low", "Close", "Volume"]])
        print(f"{min(i + 200, len(syms))}/{len(syms)}", flush=True)
    d = pd.concat(parts, axis=1)
    out = tuple(d[k].dropna(axis=1, how="all") for k in ("Open", "High", "Low", "Close", "Volume"))
    CACHE.parent.mkdir(exist_ok=True)
    pd.to_pickle(out, CACHE)
    return out


if __name__ == "__main__":
    o, *_ = journalier(refresh=True)
    print(o.shape)

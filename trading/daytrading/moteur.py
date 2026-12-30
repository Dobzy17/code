"""Moteur de backtest intraday honnête.
- La position décidée à la CLÔTURE de la bougie t est prise à l'OUVERTURE de la bougie t+1 (aucune information du futur).
- Chaque changement de position paie frais + demi-écart (en fraction du montant échangé).
- Positions : +1 (achat), 0 (rien), −1 (vente à découvert, si autorisée).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

FRAIS_BINANCE = 0.001        # 0,10 % par ordre (taker, palier de base, à vérifier sur la grille officielle)
DEMI_ECART = 0.0001          # 0,01 % : demi-écart achat/vente mesuré sur BTC (leçon 71)


def backtest(df: pd.DataFrame, decision: pd.Series, cout: float = FRAIS_BINANCE + DEMI_ECART) -> pd.DataFrame:
    """decision : position voulue à la clôture de chaque bougie. Renvoie le détail bougie par bougie."""
    pos = decision.reindex(df.index).fillna(0.0).shift(1).fillna(0.0)     # exécutée à l'ouverture suivante
    # rendement de la bougie t pour une position prise à son ouverture : close_t / open_t − 1,
    # puis de clôture à clôture tant que la position est gardée
    r_open_close = df.close / df.open - 1
    r_close_close = df.close.pct_change().fillna(0.0)
    entered = pos.ne(pos.shift(1).fillna(0.0))
    r = np.where(entered, pos * r_open_close, pos * r_close_close)
    # entre la clôture t et l'ouverture t+1 (même prix sur Binance en continu) : écart négligé, documenté
    trade = (pos - pos.shift(1).fillna(0.0)).abs()
    net = r - trade * cout
    out = pd.DataFrame({"position": pos, "rendement": net, "ordres": trade})
    out["capital"] = (1 + out.rendement).cumprod()
    return out


def bilan(res: pd.DataFrame, par_an: float) -> dict:
    cap = (1 + res.rendement).cumprod()          # recalculé sur la période demandée (bug du 12/12 : capital non remis à 1)
    jours = (cap.index[-1] - cap.index[0]).days or 1
    cagr = cap.iloc[-1] ** (365.25 / jours) - 1
    dd = min((cap / cap.cummax() - 1).min(), cap.iloc[0] - 1)
    vol = res.rendement.std() * np.sqrt(par_an)
    sharpe = res.rendement.mean() * par_an / vol if vol > 0 else float("nan")
    return {"rendement_annuel": cagr, "perte_max": dd, "sharpe": sharpe, "ordres": int(res.ordres.sum()),
            "temps_en_position": float((res.position != 0).mean())}

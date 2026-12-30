"""Jours de bourse : savoir si une clôture manquante est NORMALE (week-end, jour férié) ou un VRAI retard de données.
Jours fériés 2026-2027 de la Bourse de New York (NYSE) et d'Euronext Paris, à revérifier chaque année
sur nyse.com et euronext.com (les dates de 2027 sont établies selon les règles habituelles de chaque bourse).
"""
from __future__ import annotations

from datetime import date, timedelta

HOLIDAYS = {
    "NYSE": {
        date(2026, 1, 1), date(2026, 1, 19), date(2026, 2, 16), date(2026, 4, 3), date(2026, 5, 25), date(2026, 6, 19),
        date(2026, 7, 3), date(2026, 9, 7), date(2026, 11, 26), date(2026, 12, 25),
        date(2027, 1, 1), date(2027, 1, 18), date(2027, 2, 15), date(2027, 3, 26), date(2027, 5, 31), date(2027, 6, 18),
        date(2027, 7, 5), date(2027, 9, 6), date(2027, 11, 25), date(2027, 12, 24),
    },
    "EURONEXT": {
        date(2026, 1, 1), date(2026, 4, 3), date(2026, 4, 6), date(2026, 5, 1), date(2026, 12, 25),
        date(2027, 1, 1), date(2027, 3, 26), date(2027, 3, 29),
    },
}
TICKER_EXCHANGE = {"ACWI": "NYSE", "SPY": "NYSE", "CW8.PA": "EURONEXT"}


def is_session(day: date, exchange: str) -> bool:
    return day.weekday() < 5 and day not in HOLIDAYS[exchange]


def last_session_before(day: date, exchange: str) -> date:
    """Dernière séance TERMINÉE avant le jour `day` (le robot tourne la nuit, avant l'ouverture)."""
    d = day - timedelta(days=1)
    while not is_session(d, exchange):
        d -= timedelta(days=1)
    return d


def data_status(last_close: date, run_day: date, ticker: str) -> str:
    """« à jour », « normal (pas de séance) » ou « RETARD de N séance(s) »."""
    ex = TICKER_EXCHANGE.get(ticker, "NYSE")
    expected = last_session_before(run_day, ex)
    if last_close >= expected:
        return "à jour"
    missing, d = 0, expected
    while d > last_close:
        if is_session(d, ex):
            missing += 1
        d -= timedelta(days=1)
    return f"RETARD de {missing} séance(s) (attendu : clôture du {expected})"

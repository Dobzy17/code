import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from calendrier import data_status, last_session_before


def test_thanksgiving_is_normal():
    # nuit du 27/11/2026 : le 26 est Thanksgiving, la dernière séance est le 25
    assert last_session_before(date(2026, 11, 27), "NYSE") == date(2026, 11, 25)
    assert data_status(date(2026, 11, 25), date(2026, 11, 27), "ACWI") == "à jour"


def test_weekend_is_normal():
    assert data_status(date(2026, 11, 20), date(2026, 11, 23), "ACWI") == "à jour"   # lundi nuit : vendredi attendu


def test_real_delay_detected():
    # nuit du 28/11 : séance du 27 (vendredi) attendue, on n'a que le 25
    assert data_status(date(2026, 11, 25), date(2026, 11, 28), "ACWI").startswith("RETARD de 1")


def test_euronext_easter_monday():
    assert last_session_before(date(2026, 4, 7), "EURONEXT") == date(2026, 4, 2)

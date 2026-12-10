import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from nuit import run_steps

STEPS = [("A", "a.py", True), ("B", "b.py", False), ("C", "c.py", False)]


def test_non_blocking_failure_continues():
    r = run_steps(STEPS, lambda s: (s != "b.py", "boom" if s == "b.py" else "ok"))
    assert [x[0] for x in r] == ["A", "B", "C"] and r[1][1] is False and r[1][2] == "boom"


def test_blocking_failure_stops():
    r = run_steps(STEPS, lambda s: (s != "a.py", "panne réseau"))
    assert [x[0] for x in r] == ["A", "(arrêt)"] and not r[0][1]

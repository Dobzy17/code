import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from alertes import build

PAPER = "- **BTC-USD** cible 0% — x\n- **ETH-USD** cible 15% — y\n"
KRAKEN_OK = "- **BTC-EUR** clôture : 1 € < moyenne → cible 0%\n- **ETH-EUR** clôture : 2 € > moyenne → cible 50%\n"
KRAKEN_KO = "- **BTC-EUR** clôture : 1 € > moyenne → cible 50%\n- **ETH-EUR** clôture : 2 € > moyenne → cible 50%\n"


def test_all_green():
    assert build(PAPER, KRAKEN_OK, False, "à jour", 0, {"BTC": -0.02}, 0) == ["🟢 Aucune alerte."]


def test_disagreement_and_kill_switch_first():
    a = build(PAPER, KRAKEN_KO, True, "à jour", 0, {}, 0)
    assert a[0].startswith("🔴 COUPE-CIRCUIT") and any("DÉSACCORD sur BTC" in x for x in a)


def test_delay_streak_and_big_move():
    a = build(PAPER, KRAKEN_OK, False, "RETARD de 1 séance(s)", 3, {"BTC": -0.10}, 0)
    assert any("3 nuits de suite" in x for x in a) and any("BTC a bougé de -10%" in x for x in a)


def test_unreadable_logs():
    assert build("", KRAKEN_OK, False, "à jour", 0, {}, 0)[0].startswith("🔴 Impossible de lire")

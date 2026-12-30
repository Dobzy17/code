import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "live"))
from rapprochement import load_ledger, reconcile

LEDGER = [
    {"txid": "L1", "refid": "T1", "time": "2027-03-01 03:20:00", "type": "trade", "subtype": "", "aclass": "currency",
     "asset": "XXBT", "wallet": "spot", "amount": "0.0025", "fee": "0", "balance": "0.0025"},
    {"txid": "L2", "refid": "T1", "time": "2027-03-01 03:20:00", "type": "trade", "subtype": "", "aclass": "currency",
     "asset": "USDC", "wallet": "spot", "amount": "-150", "fee": "0.38", "balance": "0"},
    {"txid": "L3", "refid": "T2", "time": "2027-03-02 03:20:00", "type": "trade", "subtype": "", "aclass": "currency",
     "asset": "XETH", "wallet": "spot", "amount": "0.02", "fee": "0", "balance": "0.02"},
]


def test_match_and_unknown_movement():
    issues = reconcile([{"date": "2027-03-01", "actif": "BTC", "sens": "ACHAT", "quantite": "0.0025"}], load_ledger(LEDGER))
    assert len(issues) == 1 and "absent du journal" in issues[0] and "ETH" in issues[0]


def test_partial_fill_detected():
    j = [{"date": "2027-03-01", "actif": "BTC", "sens": "ACHAT", "quantite": "0.005"},
         {"date": "2027-03-02", "actif": "ETH", "sens": "ACHAT", "quantite": "0.02"}]
    issues = reconcile(j, load_ledger(LEDGER))
    assert any("PARTIELLE" in x for x in issues)


def test_all_good():
    j = [{"date": "2027-03-01", "actif": "BTC", "sens": "ACHAT", "quantite": "0.0025"},
         {"date": "2027-03-02", "actif": "ETH", "sens": "ACHAT", "quantite": "0.02"}]
    assert reconcile(j, load_ledger(LEDGER)) == ["✅ Relevé et journal concordent."]

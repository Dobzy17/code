import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "live"))
from fiscal import Op, form_2086


def test_textbook_example():
    ops = [Op("2027-01-10", "achat_eur", 1000), Op("2027-03-01", "echange", 0),
           Op("2027-06-01", "vente_eur", 500, portfolio_value=2000), Op("2027-09-01", "vente_eur", 600, portfolio_value=1800)]
    r = form_2086(ops, 2027)
    assert [c["plus_value"] for c in r["cessions"]] == [250.0, 350.0]     # 500 − 1000×500/2000 ; 600 − 750×600/1800
    assert r["prix_acquisition_restant"] == 500.0                           # 1000 − 250 − 250
    assert r["plus_value_nette"] == 600.0 and r["impot_estime"] == 180.0


def test_exchanges_only_no_tax():
    """Le robot sort vers un stablecoin : aucune cession en euros, rien d'imposable (mais 3916-bis quand même)."""
    r = form_2086([Op("2027-01-10", "achat_eur", 150), Op("2027-02-01", "echange", 0)], 2027)
    assert r["cessions"] == [] and r["impot_estime"] == 0.0 and "3916-bis" in r["rappel"]


def test_305_threshold():
    r = form_2086([Op("2027-01-10", "achat_eur", 100), Op("2027-05-01", "vente_eur", 300, portfolio_value=400)], 2027)
    assert r["exonere_seuil_305"] and r["impot_estime"] == 0.0

"""Tests du pilote automatique Revolut X avec une FAUSSE API (aucun appel réseau, aucun ordre)."""
import base64
import json
from datetime import datetime, timezone

import pandas as pd
import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from live.revolutx_auto import bot, config as C
from live.revolutx_auto.client import ClientRevolutX, ErreurAPI, message_a_signer

M = 15 * 60_000
T0 = int(datetime(2027, 1, 4, tzinfo=timezone.utc).timestamp() * 1000)   # lundi


class FausseAPI:
    """Bougies et carnet publics ; toute méthode privée fait échouer le test en mode proposition."""
    def __init__(self, bougies, ecart=0.0005, prive=False):
        self.b, self.ecart, self.prive, self.ordres, self.erreur = bougies, ecart, prive, {}, None
        self.appels_prives = 0

    def bougies(self, paire, debut, fin):
        if self.erreur:
            raise ErreurAPI(self.erreur)
        return [x for x in self.b if debut <= x["start"] < fin]

    def carnet(self, paire):
        m = float(self.b[-1]["close"])
        return {"asks": [{"price": m * (1 + self.ecart / 2)}], "bids": [{"price": m * (1 - self.ecart / 2)}]}

    def _p(self):
        self.appels_prives += 1
        if not self.prive:
            raise AssertionError("appel privé en mode proposition")

    def ordre_limite_achat(self, paire, q, prix, client_id=None):
        self._p(); oid = f"o{len(self.ordres)}"; self.ordres[oid] = {"status": "new", "filled_quantity": "0", "q": q, "prix": prix}
        return {"venue_order_id": oid}

    def ordre_vente_marche(self, paire, q, client_id=None):
        self._p(); self.ventes = getattr(self, 'ventes', 0) + 1; oid = f"v{len(self.ordres)}"; self.ordres[oid] = {"status": "filled", "average_fill_price": "100"}
        return {"venue_order_id": oid}

    def ordre(self, oid):
        self._p(); return self.ordres[oid]

    def annuler(self, oid):
        self._p(); self.ordres[oid]["status"] = "cancelled"

    def ordres_actifs(self):
        self._p(); return [{"id": k} for k, v in self.ordres.items() if v.get("status") == "new"]


def serie(closes, lows=None, t0=T0):
    lows = lows or {}
    return [{"start": t0 + i * M, "open": c, "high": c, "low": lows.get(i, c), "close": c, "volume": 1} for i, c in enumerate(closes)]


def rejouer(bg, n_passages, **kw):
    api = FausseAPI(bg, **kw)
    t = {"v": 0}
    p = bot.Pilote(api, horloge=lambda: t["v"])
    for k in range(C.FENETRE, n_passages):
        t["v"] = T0 + k * M + 20_000
        p.passage()
    return p, api


def test_proposition_suit_la_regle_figee():
    from daytrading import rebond_plushaut_fictif as rh
    closes = [100.0, 102.0, 101.0, 100.0] + [100.0] * 20
    bg = serie(closes, lows={4: 95.0})                        # limite = 102 × 0,94 = 95,88, servie
    p, api = rejouer(bg, len(bg))
    assert api.appels_prives == 0
    achats = [j for j in p.journal if j["action"] == "ACHAT SERVI" and j["paire"] == "BTC-EUR"]
    ventes = [j for j in p.journal if j["action"] == "VENTE" and j["paire"] == "BTC-EUR"]
    df = pd.DataFrame(bg).set_index(pd.to_datetime([x["start"] for x in bg], unit="ms"))
    ref = rh.simulate(df)
    assert len(achats) == len(ref) == 1 and achats[0]["prix"] == pytest.approx(ref[0]["prix_achat"])
    assert ventes and ventes[0]["heure"] == ref[0]["vente"].strftime("%Y-%m-%d %H:%M")


def test_pas_d_achat_sans_penetration_ni_le_weekend_ni_ecart_large():
    closes = [100.0, 102.0, 101.0, 100.0] + [100.0] * 12
    p, _ = rejouer(serie(closes, lows={4: 95.8}), 16)          # au-dessus du seuil 95,69 : non servi
    assert not [j for j in p.journal if j["action"] == "ACHAT SERVI"]
    samedi = T0 + 5 * 86_400_000
    p, _ = rejouer(serie(closes, lows={4: 95.0}, t0=samedi), 0)
    api = FausseAPI(serie(closes, lows={4: 95.0}, t0=samedi))
    pil = bot.Pilote(api, horloge=lambda: samedi + 4 * M + 20_000)
    pil.passage()
    assert all(s["ordre"] is None for s in pil.etat["paires"].values())
    p, _ = rejouer(serie(closes, lows={4: 95.0}), 16, ecart=0.01)
    assert not [j for j in p.journal if j["action"] == "ACHAT SERVI"]


def test_plafonds_jamais_depasses():
    closes = [100.0] * 8
    api = FausseAPI(serie(closes))
    pil = bot.Pilote(api, horloge=lambda: T0 + 6 * M + 20_000)
    for s in pil.etat["paires"].values():
        s["budget"] = 10_000.0                                 # état corrompu : le plafond codé doit quand même tenir
    pil.passage()
    for s in pil.etat["paires"].values():
        assert s["ordre"]["quantite"] * s["ordre"]["prix"] <= C.BUDGET_PAR_PAIRE_EUR + 1e-6
    assert pil.engage_total() <= C.PLAFOND_TOTAL_EUR + 1e-6
    assert C.PAIRES == ("BTC-EUR", "ETH-EUR") and C.PLAFOND_TOTAL_EUR == 500.0


def test_coupe_circuit_erreurs_et_perte():
    api = FausseAPI(serie([100.0] * 8))
    api.erreur = "HTTP 500"
    pil = bot.Pilote(api, horloge=lambda: T0 + 6 * M + 20_000)
    for _ in range(3):
        pil.passage()
    assert pil.etat["arret"] and "erreurs" in pil.etat["arret"]
    pil = bot.Pilote(FausseAPI(serie([100.0] * 8)), horloge=lambda: T0 + 6 * M + 20_000)
    for s in pil.etat["paires"].values():
        s["budget"] = 200.0                                    # 400 € < 425 € : perte > 15 %
    pil.passage()
    assert "perte" in pil.etat["arret"]
    assert all(s["ordre"] is None for s in pil.etat["paires"].values())   # aucun nouvel achat après l'arrêt


def test_mode_reel_ordre_refuse_ou_inconnu_arrete_tout():
    api = FausseAPI(serie([100.0] * 10), prive=True)
    t = {"v": T0 + 6 * M + 20_000}
    pil = bot.Pilote(api, reel=True, horloge=lambda: t["v"], pause=lambda s: None)
    pil.passage()
    assert len(api.ordres) == 2
    api.ordres["o0"]["status"] = "rejected"
    t["v"] += M
    pil.passage()
    assert "refusé" in pil.etat["arret"]
    pil2 = bot.Pilote(api, reel=True, horloge=lambda: t["v"], pause=lambda s: None)
    pil2.etat["paires"]["BTC-EUR"]["ordre"] = {"id": "inconnu", "prix": 94.0, "quantite": 1.0, "bougie": T0}
    api.ordres.pop("inconnu", None)
    api.ordre = lambda oid: (_ for _ in ()).throw(ErreurAPI("HTTP 404"))
    pil2.passage()
    assert "appel privé" in pil2.etat["arret"]


def test_envoi_reel_refuse_sans_feu_vert(tmp_path, monkeypatch):
    monkeypatch.setattr(C, "FICHIER_FEU_VERT", tmp_path / "ENVOI_REEL_AUTORISE")
    assert not bot.envoi_reel_autorise()
    (tmp_path / "ENVOI_REEL_AUTORISE").write_text("oui")
    assert not bot.envoi_reel_autorise()
    (tmp_path / "ENVOI_REEL_AUTORISE").write_text(C.PHRASE_FEU_VERT)
    assert bot.envoi_reel_autorise()


def test_signature_ed25519_et_pas_de_retrait():
    cle = Ed25519PrivateKey.generate()
    envoye = {}

    class Rep:
        status_code, text = 200, '{"data": {"venue_order_id": "x"}}'
        def json(self):
            return {"data": {"venue_order_id": "x"}}

    class Session:
        def request(self, methode, url, headers, data, timeout):
            envoye.update(methode=methode, url=url, headers=headers, data=data)
            return Rep()

    c = ClientRevolutX("cle-test", cle, Session())
    c.ordre_limite_achat("BTC-EUR", "0.00500000", "40000.00")
    h = envoye["headers"]
    msg = message_a_signer(h["X-Revx-Timestamp"], "POST", "/api/1.0/orders", "", envoye["data"])
    cle.public_key().verify(base64.b64decode(h["X-Revx-Signature"]), msg)    # lève une exception si la signature est fausse
    assert envoye["url"] == "https://revx.revolut.com/api/1.0/orders" and h["X-Revx-API-Key"] == "cle-test"
    assert not [n for n in dir(ClientRevolutX) if "retrait" in n.lower() or "withdraw" in n.lower()]
    with pytest.raises(ErreurAPI):
        ClientRevolutX().ordre("x")                               # sans clé : aucun appel privé possible


def test_limite_de_debit_reessaie():
    class R:
        def __init__(self, code):
            self.status_code, self.text = code, '{"data": []}'
        def json(self):
            return {"data": []}

    class S:
        n = 0
        def get(self, url, params, timeout):
            S.n += 1
            return R(429 if S.n < 3 else 200)

    attentes = []
    assert ClientRevolutX(session=S(), pause=attentes.append).bougies("BTC-EUR", 0, 1) == []
    assert attentes == [2, 4]


def test_vente_jamais_dupliquee_et_etat_sauve_avant_envoi():
    api = FausseAPI(serie([100.0] * 20), prive=True)
    sauvegardes = []
    t = {"v": T0 + 12 * M + 20_000}
    pil = bot.Pilote(api, reel=True, horloge=lambda: t["v"], pause=lambda s: None, sauver=lambda e: sauvegardes.append(json.dumps(e)))
    for p in C.PAIRES:
        pil.etat["paires"][p]["position"] = {"quantite": 1.0, "prix": 95.0, "vente": T0}
    vraie = api.ordre
    api.ordre = lambda oid: (_ for _ in ()).throw(ErreurAPI("HTTP 503"))   # la vente part, mais sa vérification échoue
    pil.passage()
    assert api.ventes == 2 and all(pil.etat["paires"][p]["position"]["vente_id"] for p in C.PAIRES)
    assert any('"vente_cid"' in x and '"vente_id"' not in x for x in sauvegardes)   # identifiant client noté avant l'envoi
    api.ordre = vraie
    t["v"] += M
    pil.passage()
    assert api.ventes == 2                                      # pas de seconde vente : la première est retrouvée
    assert all(pil.etat["paires"][p]["position"] is None for p in C.PAIRES)


def test_erreurs_comptees_par_paire_et_annulation_non_confirmee():
    api = FausseAPI(serie([100.0] * 10))
    vraies = api.bougies
    api.bougies = lambda paire, d, f: (_ for _ in ()).throw(ErreurAPI("HTTP 500")) if paire == "ETH-EUR" else vraies(paire, d, f)
    pil = bot.Pilote(api, horloge=lambda: T0 + 6 * M + 20_000)
    for _ in range(3):
        pil.passage()
    assert "ETH-EUR" in (pil.etat["arret"] or "")             # le succès sur BTC ne remet pas à zéro le compteur d'ETH
    api = FausseAPI(serie([100.0] * 10), prive=True)
    t = {"v": T0 + 6 * M + 20_000}
    pil = bot.Pilote(api, reel=True, horloge=lambda: t["v"], pause=lambda s: None)
    pil.passage()
    api.annuler = lambda oid: None                              # l'annulation n'aboutit pas
    t["v"] += M
    pil.passage()
    assert all(pil.etat["paires"][p]["ordre"] for p in C.PAIRES)  # ordres gardés
    assert len(api.ordres) == 2                                 # et aucun nouvel achat


def test_reconciliation_refuse_un_ordre_inconnu():
    api = FausseAPI(serie([100.0] * 10), prive=True)
    api.ordres["etranger"] = {"status": "new"}
    pil = bot.Pilote(api, reel=True)
    pil.reconcilier()
    assert "inconnu" in pil.etat["arret"]


def test_erreur_reseau_devient_erreur_api():
    import requests as rq

    class S:
        def get(self, *a, **k):
            raise rq.ConnectionError("coupure")

    with pytest.raises(ErreurAPI):
        ClientRevolutX(session=S()).carnet("BTC-EUR")


def test_vente_annulee_ou_bloquee_et_liquidation_apres_arret():
    api = FausseAPI(serie([100.0] * 20), prive=True)
    t = {"v": T0 + 12 * M + 20_000}
    pil = bot.Pilote(api, reel=True, horloge=lambda: t["v"], pause=lambda s: None)
    pil.etat["paires"]["BTC-EUR"]["position"] = {"quantite": 1.0, "prix": 95.0, "vente": T0}
    api.ordre_vente_marche = lambda paire, q, cid=None: (api.ordres.__setitem__("vx", {"status": "cancelled", "filled_quantity": "0.4",
                                                                                       "average_fill_price": "100"}), {"venue_order_id": "vx"})[1]
    pil.passage()
    pos = pil.etat["paires"]["BTC-EUR"]["position"]
    assert "annulée" in pil.etat["arret"] and pos["quantite"] == pytest.approx(0.6)
    # vente qui ne s'exécute jamais : arrêt après 4 passages, sans renvoyer d'ordre
    api2 = FausseAPI(serie([100.0] * 30), prive=True)
    pil2 = bot.Pilote(api2, reel=True, horloge=lambda: t["v"], pause=lambda s: None)
    pil2.etat["paires"]["ETH-EUR"]["position"] = {"quantite": 1.0, "prix": 95.0, "vente": T0, "vente_id": "vz", "vente_cid": "c"}
    api2.ordres["vz"] = {"status": "new"}
    for _ in range(4):
        pil2.passage()
        t["v"] += M
    assert "4 passages" in pil2.etat["arret"]
    # après un arrêt, il reste une position vendable : le programme doit continuer à liquider
    pil3 = bot.Pilote(FausseAPI(serie([100.0] * 10), prive=True), reel=True)
    pil3.etat["arret"] = "test"
    pil3.etat["paires"]["BTC-EUR"]["position"] = {"quantite": 1.0, "prix": 95.0, "vente": T0}
    assert pil3.reste_a_gerer()
    pil3.etat["paires"]["BTC-EUR"]["position"] = None
    assert not pil3.reste_a_gerer()


def test_comparer_journal(tmp_path, monkeypatch):
    from live.revolutx_auto import comparer
    j = tmp_path / "journal.csv"
    j.write_text('heure;mode;paire;action;details\n2027-01-04 01:15;PROPOSITION;BTC-EUR;ACHAT SERVI;{"prix": 95.88}\n')
    monkeypatch.setattr(comparer, "rejeu", lambda d, f: [{"heure": "2027-01-04 01:15", "paire": "BTC-EUR", "action": "ACHAT SERVI"}])
    out = comparer.comparer(comparer.lire_journal(j))
    assert "ACHAT SERVI : pilote 1, rejeu 1, communs 1" in out

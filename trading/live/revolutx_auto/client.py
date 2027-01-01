"""Accès à l'API de Revolut X. Public : bougies, carnet (sans clé). Privé : ordres signés en Ed25519.
Signature (en-têtes X-Revx-API-Key, X-Revx-Timestamp, X-Revx-Signature) : message = horodatage (ms) + MÉTHODE + chemin (/api/...) + requête + corps JSON,
signé avec la clé privée Ed25519, encodé en base64 (format décrit dans la documentation officielle et repris par la bibliothèque libre ccxt).
L'API ne propose aucun retrait : ce module n'en contient pas et n'en contiendra pas."""
from __future__ import annotations

import base64
import json
import time
import uuid
from urllib.parse import urlencode

import requests

BASE = "https://revx.revolut.com/api"


class ErreurAPI(Exception):
    pass


def message_a_signer(horodatage: str, methode: str, chemin: str, requete: str, corps: str) -> bytes:
    return (horodatage + methode.upper() + chemin + requete + corps).encode()


class ClientRevolutX:
    def __init__(self, cle_api: str | None = None, cle_privee=None, session=None, pause=time.sleep):
        self.cle_api, self.cle_privee = cle_api, cle_privee
        self.http = session or requests.Session()
        self.pause = pause

    def _get(self, url: str, params: dict) -> dict:
        for k in range(4):                                # limite de débit (HTTP 429) : on attend 2, 4 puis 8 s
            try:
                r = self.http.get(url, params=params, timeout=20)
            except requests.RequestException as e:
                raise ErreurAPI(f"réseau : {e}") from e
            if r.status_code != 429 or k == 3:
                return self._json(r)
            self.pause(2 ** (k + 1))

    # ---------- public ----------
    def bougies(self, paire: str, debut_ms: int, fin_ms: int) -> list[dict]:
        return self._get(f"{BASE}/1.0/public/candles/{paire}", {"interval": 15, "since": debut_ms, "until": fin_ms}).get("data", [])

    def carnet(self, paire: str) -> dict:
        return self._get(f"{BASE}/2.0/public/order-book/{paire}", {"limit": 5})["data"]

    # ---------- privé (mode réel uniquement) ----------
    def _prive(self, methode: str, chemin: str, params: dict | None = None, corps: dict | None = None) -> dict:
        if not (self.cle_api and self.cle_privee):
            raise ErreurAPI("clé absente : appel privé refusé")
        requete = urlencode(params or {})
        texte = json.dumps(corps, separators=(",", ":")) if corps is not None else ""
        hz = str(int(time.time() * 1000))
        sig = base64.b64encode(self.cle_privee.sign(message_a_signer(hz, methode, "/api" + chemin, requete, texte))).decode()
        h = {"X-Revx-API-Key": self.cle_api, "X-Revx-Timestamp": hz, "X-Revx-Signature": sig}
        if corps is not None:
            h["Content-Type"] = "application/json"
        url = BASE + chemin + (f"?{requete}" if requete else "")
        try:
            r = self.http.request(methode, url, headers=h, data=texte or None, timeout=20)
        except requests.RequestException as e:
            raise ErreurAPI(f"réseau : {e}") from e
        return self._json(r)

    def ordre_limite_achat(self, paire: str, quantite: str, prix: str, client_id: str | None = None) -> dict:
        corps = {"client_order_id": client_id or str(uuid.uuid4()), "symbol": paire, "side": "buy",
                 "order_configuration": {"limit": {"base_size": quantite, "price": prix}}}
        d = self._prive("POST", "/1.0/orders", corps=corps)["data"]
        return d[0] if isinstance(d, list) else d

    def ordre_vente_marche(self, paire: str, quantite: str, client_id: str | None = None) -> dict:
        corps = {"client_order_id": client_id or str(uuid.uuid4()), "symbol": paire, "side": "sell",
                 "order_configuration": {"market": {"base_size": quantite}}}
        d = self._prive("POST", "/1.0/orders", corps=corps)["data"]
        return d[0] if isinstance(d, list) else d

    def ordre(self, id_ordre: str) -> dict:
        return self._prive("GET", f"/1.0/orders/{id_ordre}")["data"]

    def ordres_actifs(self) -> list[dict]:
        return self._prive("GET", "/1.0/orders/active").get("data", [])

    def annuler(self, id_ordre: str) -> None:
        self._prive("DELETE", f"/1.0/orders/{id_ordre}")

    @staticmethod
    def _json(r) -> dict:
        if r.status_code >= 400:
            raise ErreurAPI(f"HTTP {r.status_code} : {r.text[:200]}")
        try:
            return r.json() if r.text else {}
        except ValueError as e:
            raise ErreurAPI(f"réponse illisible : {r.text[:100]}") from e


def charger_cles(fichier_cle: "Path", fichier_pem: "Path"):
    """Lit la clé API et la clé privée sur la machine de l'utilisateur (jamais dans le dépôt)."""
    from cryptography.hazmat.primitives.serialization import load_pem_private_key
    return fichier_cle.read_text().strip(), load_pem_private_key(fichier_pem.read_bytes(), None)

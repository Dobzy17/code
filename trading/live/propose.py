"""Module argent réel — MODE PROPOSITION UNIQUEMENT.

Calcule ce que le robot ferait sur un vrai compte Kraken (cours Kraken en EUR, bougies terminées),
applique tous les garde-fous, et écrit une proposition à valider par un humain.
Il n'existe AUCUN code d'envoi d'ordre dans ce dépôt : c'est voulu.

Positions réelles : à saisir à la main dans live/holdings.json (ou plus tard lues via une clé API
en lecture seule). Usage : python3 trading/live/propose.py
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from guards import REQUIRED as REQUIRED_KEYS
from guards import Limits, cap_orders, check_account, check_data, check_holdings
from kraken_data import daily_closes

HERE = Path(__file__).parent
HOLDINGS = HERE / "holdings.json"
MEMORY = HERE / "memoire.json"          # plus haut du compte + dernière proposition (pour le coupe-circuit et les doublons)
SLEEVE = {"BTC-EUR": 0.5, "ETH-EUR": 0.5}   # mêmes règles que paper.py : moitié BTC, moitié ETH
SMA_DAYS, BAND = 150, 0.05                 # trading au-delà de 5 points d'écart à la cible (accord du 18/12/2026)
TREND_BAND = 0.03                          # zone tampon ±3 % autour de la moyenne (accord du 18/11/2026)


def write(text: str) -> str:
    (HERE / "derniere_proposition.md").write_text(text)
    print(text)
    return text


def main(now: datetime | None = None) -> str:
    now = now or datetime.now(timezone.utc).replace(tzinfo=None)
    lim = Limits()
    h = json.loads(HOLDINGS.read_text()) if HOLDINGS.exists() else \
        {"eur": 0.0, "BTC-EUR": 0.0, "ETH-EUR": 0.0, "peak": 0.0, "halted": False}
    bad = check_holdings(h)
    if bad:
        return write(f"# Proposition d'ordres réels — {now:%Y-%m-%d %H:%M} UTC\n\n⛔ AUCUN ORDRE : {'; '.join(bad)}\n")
    mem = json.loads(MEMORY.read_text()) if MEMORY.exists() else {"peak": 0.0, "last": None}
    try:
        closes = {t: daily_closes(t) for t in SLEEVE}
    except Exception as e:
        # Argent réel : PAS de source de secours. Sans les cours de la plateforme d'exécution, on ne propose rien.
        return write(f"# Proposition d'ordres réels — {now:%Y-%m-%d %H:%M} UTC\n\n"
                     f"⛔ AUCUN ORDRE : cours Kraken indisponibles ({type(e).__name__}: {e}). "
                     f"Réessayer plus tard ; ne rien faire à la main sur la base d'autres cours.\n")
    last = {t: s.iloc[-1] for t, s in closes.items()}
    equity = h["eur"] + sum(h[t] * last[t] for t in SLEEVE)

    peak = max(mem.get("peak", 0.0), h.get("peak", 0.0), equity)   # plus haut enregistré automatiquement à chaque passage
    block = check_account(equity, peak, h.get("halted", False), lim)
    lines = [f"# Proposition d'ordres réels — {now:%Y-%m-%d %H:%M} UTC", "",
             f"Valeur du compte crypto : {equity:,.2f} €", ""]
    orders = []
    for t, share in SLEEVE.items():
        s = closes[t]
        reasons = check_data(s, now, lim)
        sma = s.rolling(SMA_DAYS).mean().iloc[-1]
        held = h[t] > 0
        last_px = s.iloc[-1]
        on = last_px > sma * (1 + TREND_BAND) or (held and last_px >= sma * (1 - TREND_BAND))
        lines.append(f"- **{t}** clôture {s.index[-1].date()} : {s.iloc[-1]:,.2f} € "
                     f"{'>' if on else '<'} moyenne {SMA_DAYS} j {sma:,.2f} € → cible {share if on else 0:.0%}")
        if reasons:
            lines.append(f"  - ⛔ bloqué : {'; '.join(reasons)}")
            continue
        target = share * equity if on else 0.0
        diff = target - h[t] * last[t]
        if equity > 0 and (abs(diff) / equity > BAND or (not on and h[t] > 0)):
            # vente vers stablecoin (EURC/USDC), pas en euros : pas d'impôt tant qu'on ne retire pas
            orders.append({"actif": t, "montant_eur": round(diff, 2),
                           "sens": "ACHAT" if diff > 0 else "VENTE vers stablecoin"})
    orders, notes = cap_orders(orders, lim)
    snapshot = {k: h[k] for k in REQUIRED_KEYS}
    last = mem.get("last")
    if orders and last and last.get("orders") and last.get("holdings") == snapshot:
        notes.append("POSSIBLE DOUBLON : la proposition précédente contenait déjà des ordres et holdings.json n'a pas changé depuis. "
                     "Si ces ordres ont été passés, mettre holdings.json à jour AVANT de valider quoi que ce soit.")
    MEMORY.write_text(json.dumps({"peak": peak, "last": {"date": f"{now:%Y-%m-%d %H:%M}", "orders": orders,
                                                         "holdings": snapshot}}, indent=2))
    lines += ["", "## Ordres proposés (à valider à la main sur Kraken)", ""]
    if block:
        lines += [f"⛔ AUCUN ORDRE : {'; '.join(block)}"]
    else:
        lines += [f"- {o['sens']} {o['actif']} : {abs(o['montant_eur']):,.2f} €" for o in orders] or ["- Aucun."]
        lines += [f"- ⚠️ {n}" for n in notes]
    return write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()

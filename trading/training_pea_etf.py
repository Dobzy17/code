"""Bourse : quel ETF « Monde » éligible au PEA rapporte le plus, à indice comparable ? Mesure de l'écart réel
(frais + qualité de réplication) sur la période commune, en euros, cours de clôture Yahoo.
Les frais annuels officiels sont à vérifier sur la fiche de chaque ETF (non repris ici de mémoire).
Usage : python3 trading/training_pea_etf.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from data import load_prices

ETF = {"CW8.PA": "Amundi MSCI World (le plus ancien, 2009)", "EWLD.PA": "Amundi PEA Monde (MSCI World)",
       "WPEA.PA": "iShares MSCI World Swap PEA", "DCAM.PA": "Amundi PEA Monde (MSCI World), version récente"}


def main():
    raw = load_prices(list(ETF), start="2024-01-01")
    p = raw.ffill().dropna()
    years = (p.index[-1] - p.index[0]).days / 365.25
    total = p.iloc[-1] / p.iloc[0] - 1
    ann = (1 + total) ** (1 / years) - 1
    best = ann.max()
    md = ["# ETF Monde éligibles au PEA : écart de rendement réel", "",
          f"Période commune : {p.index[0].date()} → {p.index[-1].date()} ({years:.1f} ans) : COURTE, des écarts de 0,1 à 0,3 point peuvent être du bruit.", "",
          "| ETF | Description | Rendement total | Par an | Écart avec le meilleur (par an) | Coût sur 30 ans pour 10 000 € (hypothèse prudente : 7 %/an) |",
          "|---|---|---|---|---|---|"]
    for t, lab in ETF.items():
        gap = ann[t] - best
        cost30 = 10_000 * (1.07 ** 30 - (1.07 + gap) ** 30) if gap < 0 else 0
        md.append(f"| {t} | {lab} | {total[t]:+.2%} | {ann[t]:+.2%} | {gap:+.2%} | {'—' if gap == 0 else f'−{cost30:,.0f} €'} |")
    r = p.pct_change().dropna()
    md += ["", "Corrélation quotidienne entre ces ETF : " + f"{r.corr().values[r.corr().values < 0.9999].min():.3f} au minimum "
           "(ils suivent bien le même indice ; les écarts quotidiens viennent surtout de l'heure de cotation et du bruit)."]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_pea_etf_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

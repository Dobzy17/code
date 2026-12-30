"""Bourse / fiscalité : au-delà du plafond du PEA (150 000 € de versements), où placer un ETF Monde à long terme ?
Comparaison d'une somme de 10 000 € placée N années à un rendement brut de 7 %/an :
  * compte-titres (CTO) : pas de frais d'enveloppe, flat tax 30 % (ou 31,4 %) sur le gain à la vente ;
  * assurance-vie (contrat en ligne, ETF en unités de compte) : frais de gestion annuels de 0,5 % (hypothèse, à vérifier sur le contrat),
    après 8 ans : abattement annuel de 4 600 € sur les gains retirés (personne seule), puis 7,5 % d'impôt + 17,2 % de prélèvements sociaux ;
  * PEA (référence, dans la limite du plafond) : 17,2 % de prélèvements sociaux après 5 ans.
Toutes ces règles sont À VÉRIFIER sur impots.gouv.fr au moment de décider (elles changent). Retrait en une fois à la fin.
Usage : python3 trading/training_au_dela_pea.py
"""
from __future__ import annotations

from pathlib import Path


def cto(capital, r, years, tax):
    final = capital * (1 + r) ** years
    return final - tax * (final - capital)


def assurance_vie(capital, r, years, fees=0.005, abat=4600, tax=0.075 + 0.172):
    final = capital * ((1 + r) * (1 - fees)) ** years
    gain = final - capital
    if years < 8:
        return final - 0.30 * gain
    taxable_ir = max(gain - abat, 0)
    return final - 0.172 * gain - 0.075 * taxable_ir


def pea(capital, r, years):
    final = capital * (1 + r) ** years
    return final - 0.172 * (final - capital)


def main():
    md = ["# Au-delà du PEA : assurance-vie ou compte-titres ? (10 000 € à 7 %/an brut, retrait en une fois)", "",
          "| Durée | PEA (référence) | Compte-titres, flat tax 30 % | Compte-titres, 31,4 % | Assurance-vie, frais 0,5 %/an | Assurance-vie, frais 0,8 %/an |",
          "|---|---|---|---|---|---|"]
    for y in (5, 10, 15, 20, 30):
        md.append(f"| {y} ans | {pea(10_000, .07, y):,.0f} € | {cto(10_000, .07, y, .30):,.0f} € | {cto(10_000, .07, y, .314):,.0f} € | "
                  f"{assurance_vie(10_000, .07, y):,.0f} € | {assurance_vie(10_000, .07, y, fees=.008):,.0f} € |")
    md += ["", "_Avec des sommes plus grosses, l'abattement de 4 600 € pèse moins, et l'assurance-vie perd de son avantage ; avec de petites sommes, il couvre "
           "souvent tout l'impôt sur le revenu. L'assurance-vie a aussi des avantages pour la succession, non chiffrés ici._"]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_au_dela_pea_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()

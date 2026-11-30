"""Teste plusieurs paires de seuils sur des resultats sauvegardes (sans reseau).
Execution : python seuil.py qwen3.8-27b__precises
"""
import json
import sys

from metriques import exactitude, fausses_acceptees, taux_revue, vraies_rejetees
from regles import decider


def tester_seuils(etiquette):
    with open(f"../resultats/refcheck__{etiquette}.json", encoding="utf-8") as f:
        b = json.load(f)
    print(f"=== Seuils sur {etiquette} ===")
    print("bas   haut  | fausses_acc  vraies_rej  taux_revue  exactitude")
    for bas in (0.4, 0.5, 0.6):
        for haut in (0.75, 0.85, 0.9):
            verdicts = [decider(vm, s, ab, bas, haut)
                        for vm, s, ab in zip(b["verdicts_modele"], b["scores"], b["abandons"])]
            fa = fausses_acceptees(b["types"], verdicts)
            vr = vraies_rejetees(b["types"], verdicts)
            tr = taux_revue(verdicts)
            ex = exactitude(b["attendus"], verdicts)
            print(f"{bas:<5} {haut:<5} | {fa:<11}  {vr:<10}  {tr:<10.0%}  {ex:.0%}")


if __name__ == "__main__":
    etiq = sys.argv[1] if len(sys.argv) > 1 else "qwen3.8-27b__precises"
    tester_seuils(etiq)

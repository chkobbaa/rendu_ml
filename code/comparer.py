"""Tableau comparatif de toutes les evaluations sauvegardees.
Execution : python comparer.py
"""
import glob
import json


def comparer():
    fichiers = sorted(glob.glob("../resultats/refcheck__*.json"))
    if not fichiers:
        print("Aucun resultat trouve dans ../resultats/")
        return
    print("etiquette                  | exact | prec_f | rap_f | f1_f | f1_mac | f_acc | v_rej | revue | appels | lat_med")
    for chemin in fichiers:
        with open(chemin, encoding="utf-8") as f:
            b = json.load(f)
        print(f"{b['etiquette']:<26} | {b['exactitude']:<5.0%} | {b.get('precision_fausses', 0):<6.0%} | "
              f"{b['rappel_fausses']:<5.0%} | {b.get('f1_fausses', 0):<4.0%} | {b.get('f1_macro', 0):<6.0%} | "
              f"{b['fausses_acceptees']:<5} | {b['vraies_rejetees']:<5} | {b['taux_revue']:<5.0%} | "
              f"{b['appels_moyens']:<6} | {b['latence_mediane']}s")
    print("1 reference sur 15 = ~7 points : deux references d'ecart ne prouvent rien.")


if __name__ == "__main__":
    comparer()

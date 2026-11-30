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
    print("etiquette                  | exact | rappel_f | fausses_acc | vraies_rej | revue | appels | corr_inut | lat_med")
    for chemin in fichiers:
        with open(chemin, encoding="utf-8") as f:
            b = json.load(f)
        print(f"{b['etiquette']:<26} | {b['exactitude']:<5.0%} | {b['rappel_fausses']:<8.0%} | "
              f"{b['fausses_acceptees']:<11} | {b['vraies_rejetees']:<10} | {b['taux_revue']:<5.0%} | "
              f"{b['appels_moyens']:<6} | {b['corrections_non_demandees']:<9} | {b['latence_mediane']}s")
    print("1 reference sur 25 = 4 points : deux references d'ecart ne prouvent rien.")


if __name__ == "__main__":
    comparer()

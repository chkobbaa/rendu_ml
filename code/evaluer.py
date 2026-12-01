"""Evalue l'agent sur data/references.csv avec cache des executions.
Execution : python evaluer.py qwen/qwen3.8-27b [precises|vagues]
"""
import csv
import json
import os
import statistics
import sys
import time

from dotenv import load_dotenv

from agent import MODELE, executer_agent
from audit import conclure
from metriques import (
    exactitude, f1_fausses, f1_macro, fausses_acceptees,
    precision_fausses, rappel_fausses, taux_revue, vraies_rejetees,
)
from outils import SCHEMAS, SCHEMAS_VAGUES
from regles import lire_sortie, meilleur_score

load_dotenv()


def outils_ok(appeles, t):
    if t["verdict_attendu"] == "REFUSEE":
        return appeles == []
    if "comparer_references" not in appeles:
        return False
    if t["corriger"] == "1":
        return "proposer_correction" in appeles
    return "proposer_correction" not in appeles


def charger_runs(lignes, modele, schemas, etiquette):
    os.makedirs("../data/agent", exist_ok=True)
    chemin = f"../data/agent/{etiquette}.json"
    cache = json.load(open(chemin, encoding="utf-8")) if os.path.exists(chemin) else {}
    runs = []
    for t in lignes:
        if t["id"] not in cache:
            debut = time.time()
            run = executer_agent(t["citation"], t["corriger"] == "1", modele=modele, schemas=schemas)
            run["duree_s"] = round(time.time() - debut, 2)
            cache[t["id"]] = run
            with open(chemin, "w", encoding="utf-8") as f:
                json.dump(cache, f, ensure_ascii=False, indent=2)
            print(f"{t['id']} ok ({run['duree_s']}s, {run['tokens']} tokens)", flush=True)
            time.sleep(max(2.0, run["tokens"] / 8000 * 60))
        runs.append(cache[t["id"]])
    return runs


def evaluer(modele, variante):
    schemas = SCHEMAS_VAGUES if variante == "vagues" else SCHEMAS
    etiquette = f"{modele.split('/')[-1]}__{variante}"
    lignes = list(csv.DictReader(open("../data/references.csv", encoding="utf-8")))
    runs = charger_runs(lignes, modele, schemas, etiquette)
    verdicts = [conclure(r, t["corriger"] == "1").verdict.value for r, t in zip(runs, lignes)]
    verdicts_m = [lire_sortie(r["reponse"])["verdict"] for r in runs]
    scores = [meilleur_score(r["appels"]) for r in runs]
    appeles = [[a["outil"] for a in r["appels"]] for r in runs]
    types = [t["type"] for t in lignes]
    attendus = [t["verdict_attendu"] for t in lignes]
    justes = [v == a for v, a in zip(verdicts, attendus)]
    ok_outils = [outils_ok(ap, t) for ap, t in zip(appeles, lignes)]
    durees = [r.get("duree_s", 0.0) for r in runs]
    refus = [v == "REFUSEE" for t, v in zip(types, verdicts) if t == "refus"]
    corr_inutiles = sum(t["corriger"] == "0" and "proposer_correction" in ap for t, ap in zip(lignes, appeles))
    bilan = {
        "etiquette": etiquette, "exactitude": exactitude(attendus, verdicts),
        "precision_fausses": precision_fausses(types, verdicts),
        "rappel_fausses": rappel_fausses(types, verdicts),
        "f1_fausses": f1_fausses(types, verdicts),
        "f1_macro": f1_macro(attendus, verdicts),
        "fausses_acceptees": fausses_acceptees(types, verdicts),
        "vraies_rejetees": vraies_rejetees(types, verdicts),
        "taux_revue": taux_revue(verdicts),
        "refus_corrects": sum(refus) / len(refus) if refus else 0.0,
        "corrections_non_demandees": corr_inutiles,
        "abandons_nb": sum(r["abandon"] for r in runs),
        "appels_moyens": round(sum(len(ap) for ap in appeles) / len(lignes), 2),
        "latence_min": min(durees), "latence_mediane": round(statistics.median(durees), 2),
        "latence_max": max(durees),
        "ids": [t["id"] for t in lignes], "types": types, "attendus": attendus,
        "verdicts": verdicts, "verdicts_modele": verdicts_m, "scores": scores,
        "abandons": [r["abandon"] for r in runs], "outils_ok": ok_outils,
        "justes": justes, "appeles": appeles,
    }
    os.makedirs("../resultats", exist_ok=True)
    with open(f"../resultats/refcheck__{etiquette}.json", "w", encoding="utf-8") as f:
        json.dump(bilan, f, ensure_ascii=False, indent=2)
    afficher(bilan, lignes)


def afficher(b, lignes):
    n = len(lignes)
    print(f"=== {b['etiquette']} ===")
    print(f"Exactitude : {sum(b['justes'])}/{n} ({b['exactitude']:.0%}) | F1-macro : {b['f1_macro']:.0%}")
    print(f"Precision fausses : {b['precision_fausses']:.0%} | Rappel fausses : {b['rappel_fausses']:.0%} | F1 fausses : {b['f1_fausses']:.0%}")
    print(f"Fausses acceptees : {b['fausses_acceptees']} | Vraies rejetees : {b['vraies_rejetees']}")
    print(f"Taux revue : {b['taux_revue']:.0%} | Refus corrects : {b['refus_corrects']:.0%} | Corrections non demandees : {b['corrections_non_demandees']}")
    print(f"Abandons : {b['abandons_nb']} | Appels/ref : {b['appels_moyens']} | Latence min/med/max : {b['latence_min']}s / {b['latence_mediane']}s / {b['latence_max']}s")
    for i, ok in enumerate(b["justes"]):
        if not ok:
            print(f"  Erreur {b['ids'][i]} : attendu {b['attendus'][i]}, obtenu {b['verdicts'][i]} (score={b['scores'][i]})")
    print("1 reference sur 15 = ~7 points : deux references d'ecart ne prouvent rien.")


if __name__ == "__main__":
    if os.environ.get("MODE", "simule") != "reel":
        sys.exit("evaluer.py : mettez MODE=reel dans .env")
    mod = sys.argv[1] if len(sys.argv) > 1 else MODELE
    var = sys.argv[2] if len(sys.argv) > 2 else "precises"
    evaluer(mod, var)

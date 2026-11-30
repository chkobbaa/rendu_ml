"""Orchestration de l'audit en mode simule ou reel."""
import json
import os

from dotenv import load_dotenv

from contrat import Demande, Reponse, Verdict
from regles import SEUIL_BAS, SEUIL_HAUT, decider, lire_sortie, meilleur_score
from vision import extraire_reference, verifier_image

load_dotenv()

MODE = os.environ.get("MODE", "simule")


def lancer_agent(citation, corriger):
    if MODE == "simule":
        with open("../data/simule.json", encoding="utf-8") as f:
            cas = json.load(f)
        texte = citation.lower()
        return next(c["run"] for c in cas if c["contient"] in texte)
    from agent import executer_agent
    return executer_agent(citation, corriger)


def _raison(sortie, score, verdict, abandon, seuil_bas, seuil_haut):
    if verdict == sortie["verdict"]:
        return sortie["raison"]
    if abandon or sortie["verdict"] is None:
        return f"Verdict ajuste a {verdict} : sortie du modele absente ou illisible (score={score})."
    if score is None:
        return f"Verdict ajuste a {verdict} : aucune comparaison disponible (seuils {seuil_bas}/{seuil_haut})."
    if score < seuil_bas:
        return f"Verdict force a INTROUVABLE : score {score} inferieur au seuil bas {seuil_bas}."
    if score < seuil_haut:
        return f"Verdict ajuste a REVUE_HUMAINE : score {score} dans la zone de doute ({seuil_bas} a {seuil_haut})."
    return f"Verdict ajuste a REVUE_HUMAINE : avis du modele incoherent avec un score de {score} (>= {seuil_haut})."


def conclure(run, corriger, seuil_bas=SEUIL_BAS, seuil_haut=SEUIL_HAUT):
    sortie = lire_sortie(run["reponse"])
    score = meilleur_score(run["appels"])
    verdict = decider(sortie["verdict"], score, run["abandon"], seuil_bas, seuil_haut)
    raison = _raison(sortie, score, verdict, run["abandon"], seuil_bas, seuil_haut)
    correction = None
    if corriger:
        corrs = [a["resultat"]["correction"] for a in run["appels"]
                 if a["outil"] == "proposer_correction" and "correction" in a["resultat"]]
        if corrs:
            correction = corrs[-1]
    return Reponse(verdict=verdict, score=score, raison=raison, correction=correction, mode=MODE)


def audit(demande):
    return conclure(lancer_agent(demande.citation, demande.corriger), demande.corriger)


def audit_image(octets, corriger=False):
    mime = verifier_image(octets)
    texte = extraire_reference(octets, mime)
    if len(texte) < 10 or texte.upper().startswith("AUCUNE"):
        return Reponse(verdict=Verdict.REFUSEE, score=None,
                       raison="Aucune reference bibliographique lisible sur l'image.", mode=MODE)
    return audit(Demande(citation=texte[:500], corriger=corriger))

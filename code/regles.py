"""Regles metier deterministes qui tranchent a la place du modele."""
import json

from contrat import Verdict

SEUIL_BAS = 0.5      # en dessous : aucune publication ne ressemble
SEUIL_HAUT = 0.85    # au dessus : le titre correspond


def lire_sortie(brut):
    """JSON final du modele -> {"verdict", "raison"}. Illisible : verdict None."""
    try:
        d = json.loads(brut[brut.find("{"): brut.rfind("}") + 1])
        return {"verdict": Verdict(d["verdict"]).value, "raison": str(d.get("raison", ""))}
    except (ValueError, KeyError, TypeError, AttributeError):
        return {"verdict": None, "raison": ""}


def meilleur_score(appels):
    """Plus grande similarite de titre renvoyee par comparer_references."""
    scores = [a["resultat"]["titre_similaire"] for a in appels
              if a["outil"] == "comparer_references" and "titre_similaire" in a["resultat"]]
    if scores:
        return max(scores)
    recherches = [a for a in appels if a["outil"] == "chercher_crossref"]
    if recherches and all(not a["resultat"].get("resultats") for a in recherches):
        return 0.0       # Crossref n'a rien renvoye du tout
    return None          # pas de comparaison : pas de preuve


def decider(verdict_modele, score, abandon, seuil_bas=SEUIL_BAS, seuil_haut=SEUIL_HAUT):
    if abandon or verdict_modele is None:      # boucle epuisee ou JSON illisible
        return "REVUE_HUMAINE"
    if verdict_modele == "REFUSEE":
        return "REFUSEE"
    if score is None:                          # pas de verdict sans preuve
        return "REVUE_HUMAINE"
    if score < seuil_bas:                      # REGLE METIER : le code decide, pas le modele
        return "INTROUVABLE"
    if score < seuil_haut:                     # zone de doute
        return "REVUE_HUMAINE"
    if verdict_modele in ("VERIFIEE", "INCOHERENTE"):
        return verdict_modele
    return "REVUE_HUMAINE"                     # ex. le modele dit INTROUVABLE alors que le titre correspond

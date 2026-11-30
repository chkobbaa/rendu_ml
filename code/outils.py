"""Outils de verification bibliographique via Crossref et schemas JSON.
Execution : python outils.py
"""
import difflib
import os
import re
import time

from dotenv import load_dotenv
import requests

from contrat import CrossrefIndisponible

load_dotenv()

CROSSREF = os.environ.get("CROSSREF_URL") or "https://api.crossref.org"
ENTETES = {"User-Agent": "RefCheck/1.0 (projet-etudiant)"}
CORRECTIONS = []


def _get(url, params=None):
    for tentative in range(3):
        try:
            r = requests.get(url, params=params, headers=ENTETES, timeout=15)
            if r.status_code == 429:
                time.sleep(5 * (tentative + 1))
                continue
            return r
        except requests.RequestException:
            raise CrossrefIndisponible()
    raise CrossrefIndisponible()


def _resume(item):
    titres = item.get("title") or []
    revues = item.get("container-title") or []
    auteurs = [a.get("family", "") for a in (item.get("author") or [])[:6] if a.get("family")]
    parts = (item.get("issued") or {}).get("date-parts") or [[None]]
    annee = parts[0][0] if parts and parts[0] else None
    return {"doi": item.get("DOI", ""), "titre": titres[0] if titres else "",
            "auteurs": auteurs, "annee": annee, "revue": revues[0] if revues else ""}


def chercher_crossref(titre, auteur=""):
    r = _get(f"{CROSSREF}/works", {"query.bibliographic": f"{titre} {auteur}", "rows": 3})
    if not r.ok:
        raise CrossrefIndisponible()
    items = r.json().get("message", {}).get("items", [])
    return {"resultats": [_resume(it) for it in items]}


def verifier_doi(doi):
    propre = re.sub(r"^(https?://doi\.org/|doi:)", "", doi.strip(), flags=re.IGNORECASE)
    r = _get(f"{CROSSREF}/works/{propre}")
    if r.status_code == 404:
        return {"erreur": "DOI introuvable"}
    if not r.ok:
        raise CrossrefIndisponible()
    return _resume(r.json()["message"])


def normaliser(texte):
    propre = re.sub(r"[^\w\s]", " ", texte.lower())
    return " ".join(propre.split())


def comparer_references(titre_cite, annee_citee, auteur_cite, titre_trouve, annee_trouvee, auteurs_trouves):
    sim = round(difflib.SequenceMatcher(None, normaliser(titre_cite), normaliser(titre_trouve)).ratio(), 2)
    annee_ok = int(annee_citee) == int(annee_trouvee) if annee_trouvee is not None else False
    cible = normaliser(auteur_cite)
    auteur_ok = bool(cible) and any(cible == normaliser(a) for a in auteurs_trouves)
    return {"titre_similaire": sim, "annee_identique": annee_ok, "auteur_present": auteur_ok}


def proposer_correction(titre, auteurs, annee, revue):
    texte = f"{', '.join(auteurs)} ({annee}). {titre}. {revue}."
    CORRECTIONS.append(texte)
    return {"correction": texte}


OUTILS = {
    "chercher_crossref": chercher_crossref,
    "verifier_doi": verifier_doi,
    "comparer_references": comparer_references,
    "proposer_correction": proposer_correction,
}


def executer_outil(nom, arguments):
    if nom not in OUTILS:
        return {"erreur": f"Outil inconnu : {nom}"}
    try:
        return OUTILS[nom](**arguments)
    except (TypeError, ValueError) as e:
        return {"erreur": str(e)}


def schema(nom, description, proprietes, obligatoires):
    return {"type": "function", "function": {
        "name": nom, "description": description,
        "parameters": {"type": "object", "properties": proprietes, "required": obligatoires}}}


SCHEMAS = [
    schema("chercher_crossref",
           "Cherche dans Crossref (base mondiale de publications scientifiques) les 3 publications les plus "
           "proches d'un titre. À utiliser pour toute référence à vérifier.",
           {"titre": {"type": "string", "description": "Le titre de la publication tel qu'écrit dans la référence"},
            "auteur": {"type": "string", "description": "Nom de famille du premier auteur, vide si inconnu"}},
           ["titre"]),
    schema("verifier_doi",
           "Renvoie la publication qui correspond à un DOI, ou une erreur si le DOI n'existe pas. "
           "À utiliser UNIQUEMENT si un DOI est écrit dans la référence.",
           {"doi": {"type": "string", "description": "Le DOI, par exemple 10.1038/nature14539"}}, ["doi"]),
    schema("comparer_references",
           "Compare la référence citée avec une publication trouvée : similarité des titres (0 à 1), année "
           "identique, auteur présent. À utiliser TOUJOURS après une recherche, avec le meilleur résultat, "
           "même s'il semble très différent.",
           {"titre_cite": {"type": "string"}, "annee_citee": {"type": "integer"},
            "auteur_cite": {"type": "string", "description": "Nom de famille du premier auteur cité"},
            "titre_trouve": {"type": "string"}, "annee_trouvee": {"type": "integer"},
            "auteurs_trouves": {"type": "array", "items": {"type": "string"}}},
           ["titre_cite", "annee_citee", "auteur_cite", "titre_trouve", "annee_trouvee", "auteurs_trouves"]),
    schema("proposer_correction",
           "Écrit la référence corrigée à partir de la publication trouvée. À utiliser UNIQUEMENT si "
           "l'utilisateur demande explicitement une correction.",
           {"titre": {"type": "string"}, "auteurs": {"type": "array", "items": {"type": "string"}},
            "annee": {"type": "integer"}, "revue": {"type": "string"}},
           ["titre", "auteurs", "annee", "revue"]),
]

# Variante de la comparaison : memes outils, descriptions reduites a quelques mots
SCHEMAS_VAGUES = [
    schema(s["function"]["name"], s["function"]["name"].replace("_", " "),
           {k: {x: v[x] for x in ("type", "items") if x in v}
            for k, v in s["function"]["parameters"]["properties"].items()},
           s["function"]["parameters"]["required"])
    for s in SCHEMAS
]

if __name__ == "__main__":
    print("Recherche :", chercher_crossref("Deep learning", "LeCun")["resultats"][0])
    print("DOI :", verifier_doi("10.1038/nature14539"))
    print("Comparaison :", comparer_references("Deep learning", 2015, "LeCun", "Deep learning", 2015, ["LeCun", "Bengio"]))
    print("Correction :", proposer_correction("Deep learning", ["LeCun", "Bengio"], 2015, "Nature"))

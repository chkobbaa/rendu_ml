"""Tests unitaires sans reseau et sans quota.
Execution : python test_refcheck.py
"""
import json
import os

os.environ["MODE"] = "simule"

from pydantic import ValidationError

from audit import audit_image, conclure
from contrat import Demande, FichierTropGros, FormatRefuse, Reponse
from diagnostic import diagnostic
from metriques import f1_fausses, f1_macro, precision_fausses
from outils import comparer_references
from regles import decider, lire_sortie, meilleur_score
from vision import MAX_OCTETS, verifier_image

echec = 0
total = 0


def verifier(nom, condition):
    global echec, total
    total += 1
    if not condition:
        echec += 1
        print(f"ECHEC {nom}")


verifier("decider abandon", decider("VERIFIEE", 1.0, True) == "REVUE_HUMAINE")
verifier("decider refus", decider("REFUSEE", None, False) == "REFUSEE")
verifier("decider sans preuve", decider("VERIFIEE", None, False) == "REVUE_HUMAINE")
verifier("decider score bas", decider("VERIFIEE", 0.3, False) == "INTROUVABLE")
verifier("decider zone grise", decider("VERIFIEE", 0.7, False) == "REVUE_HUMAINE")
verifier("decider verifiee", decider("VERIFIEE", 0.9, False) == "VERIFIEE")
verifier("decider incoherente", decider("INCOHERENTE", 0.9, False) == "INCOHERENTE")
verifier("decider introuvable malgre score haut", decider("INTROUVABLE", 0.95, False) == "REVUE_HUMAINE")

c1 = comparer_references("Deep learning", 2015, "LeCun", "Deep learning", 2015, ["LeCun", "Bengio"])
verifier("comparer identique", c1["titre_similaire"] == 1.0 and c1["annee_identique"] and c1["auteur_present"])
c2 = comparer_references("Deep learning", 2012, "Goodfellow", "Random forests", 2001, ["Breiman"])
verifier("comparer different", c2["titre_similaire"] < 0.5 and not c2["annee_identique"] and not c2["auteur_present"])

verifier("score avec comparaison", meilleur_score([{"outil": "comparer_references", "resultat": {"titre_similaire": 0.92}}]) == 0.92)
verifier("score recherche vide", meilleur_score([{"outil": "chercher_crossref", "resultat": {"resultats": []}}]) == 0.0)
verifier("score aucun outil", meilleur_score([]) is None)

verifier("lire_sortie propre", lire_sortie('{"verdict": "VERIFIEE", "raison": "ok"}')["verdict"] == "VERIFIEE")
verifier("lire_sortie balises", lire_sortie('```json\n{"verdict": "INCOHERENTE", "raison": "an"}\n```')["verdict"] == "INCOHERENTE")
verifier("lire_sortie invalide", lire_sortie("du texte quelconque")["verdict"] is None)
verifier("lire_sortie hors enum", lire_sortie('{"verdict": "INVENTE", "raison": "x"}')["verdict"] is None)

try:
    Demande(citation="abc")
    verifier("pydantic citation courte", False)
except ValidationError:
    verifier("pydantic citation courte", True)

try:
    Reponse(verdict="VERIFIEE", score=1.5, raison="x", mode="simule")
    verifier("pydantic score borne", False)
except ValidationError:
    verifier("pydantic score borne", True)

with open("../data/simule.json", encoding="utf-8") as f:
    simules = json.load(f)

attendus = ["INCOHERENTE", "VERIFIEE", "REFUSEE", "INTROUVABLE"]
for cas, att in zip(simules, attendus):
    rep = conclure(cas["run"], corriger=True)
    verifier(f"simule {att}", rep.verdict.value == att)

verifier("simule correction demandee", conclure(simules[0]["run"], corriger=True).correction is not None)
verifier("simule correction non demandee", conclure(simules[0]["run"], corriger=False).correction is None)

diag = diagnostic([True, True, False, False], [True, False, False, True])
verifier("diagnostic", diag == {"ok": [0], "jugement": [1], "outils": [2], "detour": [3]})

verifier("vision png", verifier_image(b"\x89PNG\r\n\x1a\nxxxx") == "image/png")
verifier("vision jpeg", verifier_image(b"\xff\xd8\xff\xe0xxxx") == "image/jpeg")

for nom_test, octets, exc in [
    ("vision pdf", b"%PDF-1.4...", FormatRefuse),
    ("vision faux png", b"%PDF-1.4...nom_en_.png", FormatRefuse),
    ("vision trop gros", b"\x89PNG\r\n\x1a\n" + b"0" * MAX_OCTETS, FichierTropGros),
]:
    try:
        verifier_image(octets)
        verifier(nom_test, False)
    except exc:
        verifier(nom_test, True)

verifier("audit_image simule", audit_image(b"\x89PNG\r\n\x1a\nxxxx", corriger=True).verdict.value == "INCOHERENTE")

verifier("precision_fausses", precision_fausses(["inventee", "vraie"], ["INTROUVABLE", "INTROUVABLE"]) == 0.5)
verifier("f1_fausses parfait", f1_fausses(["inventee", "erreur"], ["INTROUVABLE", "INCOHERENTE"]) == 1.0)
verifier("f1_macro parfait", f1_macro(["VERIFIEE", "REFUSEE"], ["VERIFIEE", "REFUSEE"]) == 1.0)

print(f"{total - echec}/{total} verifications reussies")
if echec:
    raise SystemExit(1)

"""Diagnostic d'echec : distingue erreur d'outils et erreur de jugement.
Execution : python diagnostic.py qwen3.8-27b__precises
"""
import json
import sys


def diagnostic(outils_ok, justes):
    cases = {"ok": [], "jugement": [], "outils": [], "detour": []}
    for i, (ok, j) in enumerate(zip(outils_ok, justes)):
        if ok and j:
            cases["ok"].append(i)
        elif ok and not j:
            cases["jugement"].append(i)
        elif not ok and not j:
            cases["outils"].append(i)
        else:
            cases["detour"].append(i)
    return cases


def afficher_diagnostic(etiquette):
    with open(f"../resultats/refcheck__{etiquette}.json", encoding="utf-8") as f:
        b = json.load(f)
    c = diagnostic(b["outils_ok"], b["justes"])
    print(f"=== Diagnostic {etiquette} ===")
    print(f"              | Verdict juste | Verdict faux")
    print(f"Outils OK     | {len(c['ok']):<13} | {len(c['jugement'])} (jugement)")
    print(f"Outils KO     | {len(c['detour']):<13} | {len(c['outils'])} (outils)")
    for i in c["jugement"] + c["outils"]:
        cause = "jugement" if i in c["jugement"] else "outils"
        print(f"  [{cause}] {b['ids'][i]} : attendu {b['attendus'][i]}, obtenu {b['verdicts'][i]}")


if __name__ == "__main__":
    etiq = sys.argv[1] if len(sys.argv) > 1 else "qwen3.8-27b__precises"
    afficher_diagnostic(etiq)

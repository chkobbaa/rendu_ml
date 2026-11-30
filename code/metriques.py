"""Cinq fonctions simples de mesure des verdicts RefCheck."""

FAUSSES = ("inventee", "erreur")


def exactitude(attendus, verdicts):
    if not attendus:
        return 0.0
    return sum(a == v for a, v in zip(attendus, verdicts)) / len(attendus)


def rappel_fausses(types, verdicts):
    cibles = [v for t, v in zip(types, verdicts) if t in FAUSSES]
    if not cibles:
        return 0.0
    return sum(v in ("INTROUVABLE", "INCOHERENTE") for v in cibles) / len(cibles)


def fausses_acceptees(types, verdicts):
    return sum(t in FAUSSES and v == "VERIFIEE" for t, v in zip(types, verdicts))


def vraies_rejetees(types, verdicts):
    return sum(t == "vraie" and v in ("INTROUVABLE", "INCOHERENTE") for t, v in zip(types, verdicts))


def taux_revue(verdicts):
    if not verdicts:
        return 0.0
    return sum(v == "REVUE_HUMAINE" for v in verdicts) / len(verdicts)

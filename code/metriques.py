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


def precision_fausses(types, verdicts):
    pred_f = [t for t, v in zip(types, verdicts) if v in ("INTROUVABLE", "INCOHERENTE")]
    if not pred_f:
        return 0.0
    return sum(t in FAUSSES for t in pred_f) / len(pred_f)


def f1_fausses(types, verdicts):
    p = precision_fausses(types, verdicts)
    r = rappel_fausses(types, verdicts)
    return 2 * p * r / (p + r) if (p + r) else 0.0


def f1_macro(attendus, verdicts):
    classes = sorted(set(attendus))
    if not classes:
        return 0.0
    scores = []
    for c in classes:
        tp = sum(a == c and v == c for a, v in zip(attendus, verdicts))
        fp = sum(a != c and v == c for a, v in zip(attendus, verdicts))
        fn = sum(a == c and v != c for a, v in zip(attendus, verdicts))
        scores.append(2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0.0)
    return sum(scores) / len(scores)

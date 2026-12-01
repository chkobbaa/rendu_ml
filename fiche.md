# Fiche synthese — RefCheck

## Theme
Verification automatisee de references bibliographiques contre l'API publique Crossref par un agent LLM encadre par des regles deterministes et un contrat FastAPI/Pydantic.

## Tableau des mesures (15 references)

| Evaluation | Exactitude | Precision fausses | Rappel fausses | F1 fausses | F1-macro | Fausses acceptees | Vraies rejetees | Taux revue | Appels/ref | Corr. inutiles | Latence med. |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `qwen3.8-27b__precises` | 73% (11/15) | 80% | 67% | 73% | 65% | 0 | 0 | 20% | 2.6 | 0 | 3.45s |
| `gpt-oss-20b__precises` | `<a remplir>` | `<a remplir>` | `<a remplir>` | `<a remplir>` | `<a remplir>` | `<a remplir>` | `<a remplir>` | `<a remplir>` | `<a remplir>` | `<a remplir>` | `<a remplir>` |
| `qwen3.8-27b__vagues` | `<a remplir>` | `<a remplir>` | `<a remplir>` | `<a remplir>` | `<a remplir>` | `<a remplir>` | `<a remplir>` | `<a remplir>` | `<a remplir>` | `<a remplir>` | `<a remplir>` |

## Seuils choisis et justification

- `SEUIL_BAS` retenu : `0.6` (au lieu de `0.5`)
- `SEUIL_HAUT` retenu : `0.85`
- Justification (issues de `python seuil.py qwen3.8-27b__precises`) : la paire `(0.6, 0.85)` garde **0 fausse acceptee** et **0 vraie rejetee**, tout en reduisant le taux de revue humaine de **20% a 13%** et en montant l'exactitude a **80%** (12/15).

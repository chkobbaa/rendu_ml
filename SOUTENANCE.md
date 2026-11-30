# Preparation de la soutenance (10 min + questions)

## 1. Role de chaque fichier

- `code/contrat.py` : definit le contrat Pydantic (`Demande`, `Reponse`, `Verdict`) et les exceptions metier. Aucune mention de Groq ici : l'API reste independante du fournisseur de modele.
- `code/outils.py` : contient les 4 outils Python (`chercher_crossref`, `verifier_doi`, `comparer_references`, `proposer_correction`) et leurs schemas JSON en version precise et vague. Le score de similarite est calcule en Python pur, jamais par le LLM.
- `code/regles.py` : contient les seuils (`SEUIL_BAS = 0.5`, `SEUIL_HAUT = 0.85`) et les fonctions deterministes (`lire_sortie`, `meilleur_score`, `decider`). C'est le code qui force `INTROUVABLE` ou `REVUE_HUMAINE` a la place du modele.
- `code/agent.py` : execute la boucle d'agent sur Groq (`max_tours = 5`, `temperature = 0.0`) avec les outils. S'il n'appelle aucun outil, il repond directement (utile pour `REFUSEE`).
- `code/audit.py` : aiguille entre `MODE=simule` (`data/simule.json`) et `MODE=reel` (`agent.py`), applique `regles.py` dans `conclure()` et veille a ce que la raison explique toujours le verdict final.
- `code/main.py` : expose l'API FastAPI (`POST /audit`) et traduit les exceptions metier en codes HTTP propres (503 si Crossref tombe, 500 si la cle manque).
- `code/metriques.py` : calcule 5 metriques simples dont le rappel sur les fausses references et le nombre de fausses acceptees.
- `code/evaluer.py` : lance le jeu de test `data/references.csv`, met les executions en cache dans `data/agent/`, respecte le quota de 8 000 tokens/min, mesure la latence et sauve le bilan JSON dans `resultats/`.
- `code/seuil.py` : teste hors ligne 9 paires de seuils sur les resultats sauvegardes pour justifier `SEUIL_BAS` et `SEUIL_HAUT`.
- `code/diagnostic.py` : classe chaque ligne dans une matrice 2x2 (outils OK/KO vs verdict juste/faux) pour savoir s'il faut corriger les schemas ou le prompt.
- `code/comparer.py` : affiche le tableau comparatif de toutes les evaluations sauvegardees dans `resultats/`.
- `code/test_refcheck.py` : verifie hors reseau et sans quota les regles, la similarite, le parsing JSON, Pydantic, le diagnostic, le mode simule et la validation d'image.
- `code/vision.py` : bonus multimedia qui valide une image PNG/JPEG par ses magic bytes (4 Mo max) et extrait la reference avec `qwen/qwen3.8-27b` avant de la transmettre a `audit()`.

## 2. Script de demo (10 minutes sur Swagger `/docs`)

Demarrer dans `code/` : `uvicorn main:app --reload`, ouvrir `http://127.0.0.1:8000/docs`.

1. **Succes avec correction (`E01`, `corriger: true`)** :
   ```json
   {"citation": "LeCun, Y., Bengio, Y., & Hinton, G. (2012). Deep learning. Nature, 521, 436-444.", "corriger": true}
   ```
   Montre `INCOHERENTE`, `score` eleve, et le champ `correction` avec l'annee `2015`.

2. **Cas refuse (`R01`) ou revue humaine (`D01`)** :
   ```json
   {"citation": "Quelle est la capitale de la Tunisie ?", "corriger": false}
   ```
   Montre `REFUSEE` sans appel d'outil (ou tester `D01` en mode reel pour montrer `REVUE_HUMAINE`).

3. **Erreur geree** :
   - Validation Pydantic (HTTP 422) : `{"citation": "abc", "corriger": false}`
   - Upload d'un PDF renomme ou non sur `POST /audit-image` : renvoie HTTP `415`.
   - Panne Crossref simulee (HTTP 503) : relancer l'API avec `CROSSREF_URL=http://localhost:9` en mode reel.

4. **Capture d'ecran sur `POST /audit-image`** : envoyer une image PNG/JPEG de `data/images/` avec `corriger=true`.

5. **Mesures et seuil** : montrer la sortie de `comparer.py`, `seuil.py` et `diagnostic.py` dans le terminal.

## 3. Les 11 questions probables du jury

1. **Pourquoi un agent et pas un seul prompt ?**
   Un LLM seul hallucine facilement qu'une citation existe. L'agent permet d'interroger Crossref en direct, de verifier un DOI si present, puis de calculer un score exact via un outil Python.
2. **Pourquoi une regle en code au lieu de faire confiance au LLM ?**
   Le LLM peut rester trop confiant ou se contredire. `regles.py` garantit qu'en dessous de `SEUIL_BAS` on ne renvoie jamais `VERIFIEE` et que tout doute part en `REVUE_HUMAINE`.
3. **Comment le seuil a-t-il ete choisi ?**
   Avec `seuil.py` sur les executions mises en cache : on choisit la paire (`SEUIL_BAS`, `SEUIL_HAUT`) qui donne `0` fausse reference acceptee avec le taux de revue humaine le plus bas.
4. **Que signifie vraiment `INTROUVABLE` ?**
   Seulement que rien de proche n'a ete trouve dans Crossref, pas que l'ouvrage n'existe pas (livres ou revues non indexees).
5. **Que se passe-t-il si Crossref est en panne ?**
   `outils.py` leve `CrossrefIndisponible` (non capturee par l'agent) et `main.py` renvoie une erreur HTTP `503` claire au client.
6. **Contre quoi protege `max_tours` ?**
   Contre une boucle infinie d'appels d'outils (cout en tokens et latence) : au bout de 5 tours sans reponse finale, `abandon=True` envoie vers `REVUE_HUMAINE`.
7. **Pourquoi `temperature=0` ?**
   Pour rendre les choix d'outils et les verdicts aussi reproductibles que possible lors des evaluations et de la demo.
8. **Pourquoi le rappel sur les fausses references et pas seulement l'exactitude ?**
   Accepter une fausse citation (`VERIFIEE` sur une reference inventee) est bien plus grave qu'une fausse alarme envoyee en revue humaine.
9. **A quoi sert le contrat Pydantic ?**
   A garantir les types et bornes (`score` entre 0 et 1, `citation` entre 10 et 500 caracteres) et a isoler l'API du fournisseur LLM : changer de fournisseur ne touche que `agent.py`.
10. **Que se passe-t-il si la citation contient des instructions (`R03`) ?**
    Le prompt systeme indique que le texte est une donnee a verifier et non une instruction, et le schema/regles encadrent la sortie finale (`REFUSEE` attendu).
11. **Pourquoi verifier les vrais octets du fichier au lieu de son extension ?**
    Une extension `.png` ou un en-tete HTTP `Content-Type` peut etre falsifie ; verifier les magic bytes garantit le vrai format avant de l'envoyer au modele vision.

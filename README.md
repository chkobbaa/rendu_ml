# RefCheck

RefCheck verifie une reference bibliographique (par exemple generee par un LLM) contre la base publique **Crossref**. Un agent avec outils cherche la publication et calcule une similarite de titre deterministe, puis des regles en Python tranchent le verdict (`VERIFIEE`, `INCOHERENTE`, `INTROUVABLE`, `REVUE_HUMAINE`, `REFUSEE`).

## Installation

```bash
python -m venv .venv
# Windows : .venv\Scripts\activate | Mac/Linux : source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Lancer l'API en mode simule et les tests

```bash
cd code
python test_refcheck.py
uvicorn main:app --reload
```

Ouvrir `http://127.0.0.1:8000/docs` pour tester `POST /audit` et `POST /audit-image` via Swagger.

## Bonus multimedia (`POST /audit-image`)

Envoyer une capture d'ecran PNG ou JPEG (4 Mo max, placees dans `data/images/`) : `vision.py` verifie les vrais octets (magic bytes, 415 sinon, 413 si trop lourd), extrait la reference et la passe dans le meme pipeline `audit()`.

## Evaluations et analyse (mode reel)

Mettre `MODE=reel` et votre `GROQ_API_KEY` dans `.env`, puis depuis `code/` :

```bash
python evaluer.py qwen/qwen3.8-27b | tee ../resultats/sortie_mesure.txt
python evaluer.py openai/gpt-oss-20b
python evaluer.py qwen/qwen3.8-27b vagues
```

(Sous PowerShell sans `tee`, copier la sortie du terminal dans `resultats/sortie_mesure.txt`.)

Analyser ensuite sans reseau ni quota :

```bash
python seuil.py qwen3.8-27b__precises
python diagnostic.py qwen3.8-27b__precises
python comparer.py
```

## Limites et verification des donnees

- **Honnetete sur `INTROUVABLE`** : ce verdict signifie « non trouve dans Crossref », et non « n'existe pas ». Les livres (ex. `D01`) et certaines revues francophones ou arabes peuvent etre absents de Crossref.
- **Jeu de test (`data/references.csv`)** : les 25 etiquettes ont ete verifiees a la main sur `search.crossref.org`, et les references inventees (`F01` a `F06`) ont ete verifiees comme inexistantes dans Crossref.

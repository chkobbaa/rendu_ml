"""API FastAPI de verification de references bibliographiques.
Execution : uvicorn main:app --reload
"""
from fastapi import FastAPI, HTTPException

from audit import audit
from contrat import CleManquante, CrossrefIndisponible, Demande, Reponse

app = FastAPI(title="RefCheck")


@app.post("/audit", response_model=Reponse)
def route_audit(demande: Demande):
    try:
        return audit(demande)
    except CrossrefIndisponible:
        raise HTTPException(503, "Crossref est injoignable, reessayez plus tard.")
    except CleManquante:
        raise HTTPException(500, "GROQ_API_KEY manquante : ajoutez-la dans le fichier .env.")

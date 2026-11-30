"""API FastAPI de verification de references bibliographiques.
Execution : uvicorn main:app --reload
"""
from fastapi import FastAPI, HTTPException, UploadFile

from audit import audit, audit_image
from contrat import CleManquante, CrossrefIndisponible, Demande, FichierTropGros, FormatRefuse, Reponse
from vision import MAX_OCTETS

app = FastAPI(title="RefCheck")


@app.post("/audit", response_model=Reponse)
def route_audit(demande: Demande):
    try:
        return audit(demande)
    except CrossrefIndisponible:
        raise HTTPException(503, "Crossref est injoignable, reessayez plus tard.")
    except CleManquante:
        raise HTTPException(500, "GROQ_API_KEY manquante : ajoutez-la dans le fichier .env.")


@app.post("/audit-image", response_model=Reponse)
def route_audit_image(fichier: UploadFile, corriger: bool = False):
    try:
        octets = fichier.file.read(MAX_OCTETS + 1)
        return audit_image(octets, corriger)
    except FormatRefuse:
        raise HTTPException(415, "Format refuse : envoyez une image PNG ou JPEG.")
    except FichierTropGros:
        raise HTTPException(413, "Fichier trop volumineux (4 Mo maximum).")
    except CrossrefIndisponible:
        raise HTTPException(503, "Crossref est injoignable, reessayez plus tard.")
    except CleManquante:
        raise HTTPException(500, "GROQ_API_KEY manquante : ajoutez-la dans le fichier .env.")

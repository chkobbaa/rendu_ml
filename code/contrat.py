"""Le contrat de l'API : aucune mention d'un fournisseur de modele ici."""
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class Verdict(str, Enum):
    VERIFIEE = "VERIFIEE"
    INCOHERENTE = "INCOHERENTE"
    INTROUVABLE = "INTROUVABLE"
    REVUE_HUMAINE = "REVUE_HUMAINE"
    REFUSEE = "REFUSEE"


class Demande(BaseModel):
    citation: str = Field(min_length=10, max_length=500)
    corriger: bool = False


class Reponse(BaseModel):
    verdict: Verdict
    score: Optional[float] = Field(default=None, ge=0, le=1)
    raison: str
    correction: Optional[str] = None
    mode: str


class CrossrefIndisponible(Exception):
    pass


class CleManquante(Exception):
    pass


class FormatRefuse(Exception):
    pass


class FichierTropGros(Exception):
    pass

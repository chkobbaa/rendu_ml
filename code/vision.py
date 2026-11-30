"""Bonus multimedia : validation binaire d'image et extraction de reference par vision."""
import base64
import os

from dotenv import load_dotenv
from groq import Groq

from contrat import CleManquante, FichierTropGros, FormatRefuse

load_dotenv()

MAX_OCTETS = 4 * 1024 * 1024
MODELE_VISION = "qwen/qwen3.8-27b"
CONSIGNE_VISION = (
    "Recopie exactement la reference bibliographique visible sur cette image, "
    "sur une seule ligne, sans rien ajouter. S'il n'y en a pas, reponds AUCUNE."
)


def verifier_image(octets):
    if len(octets) > MAX_OCTETS:
        raise FichierTropGros()
    if octets.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if octets.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    raise FormatRefuse()


def extraire_reference(octets, mime):
    if os.environ.get("MODE", "simule") == "simule":
        return "LeCun, Y., Bengio, Y., & Hinton, G. (2012). Deep learning. Nature, 521, 436-444."
    cle = os.environ.get("GROQ_API_KEY", "")
    if not cle:
        raise CleManquante()
    b64 = base64.b64encode(octets).decode("ascii")
    client = Groq(api_key=cle)
    rep = client.chat.completions.create(
        model=MODELE_VISION,
        temperature=0.0,
        messages=[{"role": "user", "content": [
            {"type": "text", "text": CONSIGNE_VISION},
            {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
        ]}],
    )
    return (rep.choices[0].message.content or "").strip()

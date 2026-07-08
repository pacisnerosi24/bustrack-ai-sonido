import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    PUERTO_API = int(os.getenv("PUERTO_API", 8000))
    QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
    QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", "")
    UMBRAL_CONFIANZA = float(os.getenv("UMBRAL_CONFIANZA", 75.0))
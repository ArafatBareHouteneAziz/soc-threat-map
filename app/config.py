import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

MAX_INCIDENTS = int(os.getenv("MAX_INCIDENTS", "500"))
CAMEROON_LAT = float(os.getenv("CAMEROON_LAT", "5.96"))
CAMEROON_LNG = float(os.getenv("CAMEROON_LNG", "12.0"))

HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))

import os
from dotenv import load_dotenv

load_dotenv()

# ==========================================================
# BASE DE DATOS
# ==========================================================
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL no está definida en el entorno")

# ==========================================================
# JWT / SEGURIDAD
# ==========================================================
SECRET_KEY = os.getenv("SECRET_KEY")
TOKEN_ALGORITHM = os.getenv("TOKEN_ALGORITHM", "HS256")
TOKEN_EXP_MINUTES = int(os.getenv("TOKEN_EXP_MINUTES", 60))

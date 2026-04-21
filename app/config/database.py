from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config.settings import DATABASE_URL

# ==========================================================
# ENGINE SQLALCHEMY
# ==========================================================
# - pool_pre_ping: valida conexiones antes de usarlas
# - pool_recycle: evita cortes por wait_timeout de MySQL
# - pool_size / max_overflow: controlan concurrencia
# ==========================================================

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=30,   
    pool_size=10,
    max_overflow=20,
    pool_timeout=30,
    echo=False
)

# ==========================================================
# SESIÓN
# ==========================================================

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
    bind=engine
)

# ==========================================================
# BASE DE MODELOS
# ==========================================================

Base = declarative_base()

# ==========================================================
# DEPENDENCIA FASTAPI
# ==========================================================

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

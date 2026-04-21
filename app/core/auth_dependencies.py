# app/core/auth_dependencies.py

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.services.jwt_service import verificar_token
from app.config.database import SessionLocal
from app.models.usuario_model import ComUsuario


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(request: Request, db: Session = Depends(get_db)):
    """
    Obtiene el usuario autenticado leyendo el header Authorization: Bearer <token>
    (El token viene desde localStorage en el frontend).
    """

    # Leer header Authorization
    auth_header = request.headers.get("Authorization")

    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Token requerido")

    # Extraer token
    token = auth_header.split(" ")[1]

    # Validar token
    usuario_id = verificar_token(token)

    # Buscar usuario en BD
    user = db.query(ComUsuario).filter(ComUsuario.id == int(usuario_id)).first()

    if not user:
        raise HTTPException(status_code=401, detail="Usuario no encontrado")

    return user

# app/services/jwt_service.py
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from fastapi import HTTPException
from app.config.settings import SECRET_KEY, TOKEN_ALGORITHM, TOKEN_EXP_MINUTES

def crear_token_jwt(data: dict) -> str:
    """
    Crea un token JWT firmado con SECRET_KEY y que expira según TOKEN_EXP_MINUTES.
    """
    to_encode = data.copy()

    # Establecer expiración
    expire = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_EXP_MINUTES)
    to_encode.update({
        "exp": expire,
        "iat": datetime.now(timezone.utc)
    })

    # Asegurar compatibilidad de tipo
    if "sub" in to_encode:
        to_encode["sub"] = str(to_encode["sub"])

    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=TOKEN_ALGORITHM)
    return encoded_jwt


def verificar_token(token: str) -> str:
    """
    Verifica el JWT y retorna el ID del usuario si es válido.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[TOKEN_ALGORITHM])
        usuario_id = payload.get("sub")
        if usuario_id is None:
            raise HTTPException(status_code=401, detail="Token inválido")
        return usuario_id
    except JWTError:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")

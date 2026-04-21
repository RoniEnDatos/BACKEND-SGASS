from fastapi import HTTPException, Request
from sqlalchemy.orm import Session

from app.models.usuario_model import ComUsuario
from app.services.seguridad_service import verificar_contrasenia
from app.services.jwt_service import crear_token_jwt, verificar_token
from app.schemas.login_schema import LoginSchema


def login_usuario(db: Session, datos: LoginSchema):
    usuario = db.query(ComUsuario).filter(
        ComUsuario.usuario == datos.usuario,
        ComUsuario.activo == True
    ).first()

    if not usuario or not verificar_contrasenia(
        datos.contrasenia,
        usuario.contrasenia
    ):
        raise HTTPException(
            status_code=401,
            detail="Credenciales inválidas"
        )

    token = crear_token_jwt({"sub": usuario.id})

    return {"token": token}


def obtener_usuario_actual(request: Request, db: Session):
    """
    Extrae token, lo valida y devuelve el usuario autenticado.
    """

    auth_header = request.headers.get("Authorization")

    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Token requerido")

    token = auth_header.split(" ")[1]
    usuario_id = verificar_token(token)

    usuario = (
        db.query(ComUsuario)
        .filter(ComUsuario.id == usuario_id, ComUsuario.activo == True)
        .first()
    )

    if not usuario:
        raise HTTPException(
            status_code=404,
            detail="Usuario no encontrado o inactivo"
        )

    return {
        "id": usuario.id,
        "nombre": usuario.nombre,
        "apellidos": usuario.apellidos,
        "usuario": usuario.usuario,
        "empresaId": usuario.empresaId,
        "empresaNombre": usuario.empresa.empresa if usuario.empresa else None,
        "cargoId": usuario.cargoId,
        "cargoNombre": usuario.cargo.nombre if usuario.cargo else None,
    }


def logout_usuario():
    return {"message": "Sesión cerrada"}

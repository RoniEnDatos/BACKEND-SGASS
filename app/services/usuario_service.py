from sqlalchemy.orm import Session
from app.models.usuario_model import ComUsuario
from app.models.com_cargo_model import ComCargo
from app.schemas.usuario_schema import UsuarioCreateSchema
from app.services.seguridad_service import encriptar_contrasenia


# ==========================================================
# SERVICIO DE USUARIOS
# ==========================================================
# Responsabilidad:
# - Implementar reglas de negocio
# - Validar consistencia del dominio
# - NO conocer HTTP ni FastAPI
# ==========================================================

def crear_usuario(db: Session, datos: UsuarioCreateSchema):
    """
    Regla de negocio: creación de un usuario.
    """

    # Verificar unicidad del usuario
    existe = db.query(ComUsuario).filter(
        ComUsuario.usuario == datos.usuario
    ).first()

    if existe:
        raise ValueError("USUARIO_EXISTE")

    # Verificar que el cargo exista y esté activo
    cargo = db.query(ComCargo).filter_by(
        id=datos.cargoId,
        activo=True
    ).first()

    if not cargo:
        raise ValueError("CARGO_INVALIDO")

    # Crear entidad usuario
    nuevo = ComUsuario(
        nombre=datos.nombre,
        apellidos=datos.apellidos,
        usuario=datos.usuario,
        contrasenia=encriptar_contrasenia(datos.contrasenia),
        empresaId=datos.empresaId,
        cargoId=datos.cargoId,
        activo=True
    )

    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)

    return nuevo

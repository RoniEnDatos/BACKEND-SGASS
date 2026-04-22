from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from app.models.usuario_model import ComUsuario
from app.services.usuario_service import crear_usuario
from app.services.usuario_visibilidad_service import obtener_usuarios_visibles


# ==========================================================
# CONTROLLER DE USUARIOS
# ==========================================================
# Responsabilidad:
# - Orquestar casos de uso
# - Traducir errores de negocio a HTTP
# ==========================================================

def registrar_usuario(db: Session, datos):
    try:
        usuario = crear_usuario(db, datos)

        return {
            "id": usuario.id,
            "nombre": usuario.nombre,
            "apellidos": usuario.apellidos,
            "usuario": usuario.usuario,
            "empresaId": usuario.empresaId,
            "empresaNombre": usuario.empresa.empresa,
            "cargoId": usuario.cargoId,
            "cargoNombre": usuario.cargo.nombre
        }

    except ValueError as e:
        if str(e) == "USUARIO_EXISTE":
            raise HTTPException(
                status_code=400,
                detail="Usuario ya existe"
            )

        if str(e) == "CARGO_INVALIDO":
            raise HTTPException(
                status_code=404,
                detail="Cargo no encontrado o inactivo"
            )
        raise
    
def obtener_usuarios(db: Session, usuario_actual: ComUsuario):
    """
    Caso de uso: listado de usuarios VISIBLES según jerarquía.
    """

    ids_visibles = obtener_usuarios_visibles(db, usuario_actual)

    usuarios = (
        db.query(ComUsuario)
        .filter(ComUsuario.id.in_(ids_visibles))
        .options(
            joinedload(ComUsuario.empresa),
            joinedload(ComUsuario.cargo)
        )
        .all()
    )

    resultado = []
    for u in usuarios:
        resultado.append({
            "id": u.id,
            "nombre": u.nombre,
            "apellidos": u.apellidos,
            "usuario": u.usuario,
            "empresaId": u.empresa.id if u.empresa else None,
            "empresaNombre": u.empresa.empresa if u.empresa else None,
            "cargoId": u.cargo.id if u.cargo else None,
            "cargoNombre": u.cargo.nombre if u.cargo else None
        })
    return resultado

def obtener_usuarios_por_mi_empresa(db: Session, usuario_actual: ComUsuario):
    """
    Caso de uso: listado de usuarios activos de la misma empresa del usuario autenticado.

    Propósito:
    - Módulo de asistencia (reemplazos, selección de personal)
    - Evitar traer usuarios de otras empresas

    Regla:
    - Se filtra por empresaId del usuario autenticado
    - Solo usuarios activos
    """

    usuarios = (
        db.query(ComUsuario)
        .filter(ComUsuario.empresaId == usuario_actual.empresaId)
        .filter(ComUsuario.activo == True)
        .order_by(ComUsuario.apellidos.asc(), ComUsuario.nombre.asc())
        .all()
    )

    resultado = []
    for u in usuarios:
        resultado.append({
            "id": u.id,
            "nombre": u.nombre,
            "apellidos": u.apellidos,
            "usuario": u.usuario,
            "empresaId": u.empresaId,
            "cargoId": u.cargoId,
        })
    return resultado

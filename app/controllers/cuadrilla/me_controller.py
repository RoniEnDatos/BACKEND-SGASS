from sqlalchemy.orm import Session, joinedload

from app.models.cuadrillas import CuadrillaUsuario
from app.models.cuadrillas import EmpresaCuadrilla
from app.models.usuario_model import ComUsuario

def get_cuadrilla_activa_de_usuario(db: Session, usuario_id: int):
    """
    Obtiene la cuadrilla activa del usuario.

    Condiciones:
    - cuadrilla_usuario.activo = True
    - empresa_cuadrilla.activo = True

    Retorna:
    - El registro CuadrillaUsuario con su relación cuadrilla o None si no existe.
    """

    return (
        db.query(CuadrillaUsuario)
        .join(EmpresaCuadrilla, EmpresaCuadrilla.id == CuadrillaUsuario.cuadrillaId)
        .options(joinedload(CuadrillaUsuario.cuadrilla))
        .filter(CuadrillaUsuario.usuarioId == usuario_id)
        .filter(CuadrillaUsuario.activo == True)
        .filter(EmpresaCuadrilla.activo == True)
        .first()
    )


def get_integrantes_de_cuadrilla(db: Session, cuadrilla_id: int, exclude_user_id: int = None):
    """
    Lista integrantes activos de una cuadrilla.

    Parámetros:
    - cuadrilla_id: id de la cuadrilla
    - exclude_user_id: si se envía, excluye ese usuario del resultado
      (caso típico: el usuario que está pasando lista)
    """

    query = (
        db.query(CuadrillaUsuario)
        .options(joinedload(CuadrillaUsuario.usuario))
        .filter(CuadrillaUsuario.cuadrillaId == cuadrilla_id)
        .filter(CuadrillaUsuario.activo == True)
    )

    # Excluir al usuario actual desde la tabla de relación
    if exclude_user_id is not None:
        query = query.filter(CuadrillaUsuario.usuarioId != exclude_user_id)

    asignaciones = query.all()

    resultado = []
    for a in asignaciones:
        u = a.usuario
        if not u:
            continue

        if hasattr(u, "activo") and u.activo is False:
            continue

        resultado.append({
            "usuarioId": u.id,
            "nombre": u.nombre,
            "apellidos": u.apellidos,
            "usuario": u.usuario,
        })

    return resultado

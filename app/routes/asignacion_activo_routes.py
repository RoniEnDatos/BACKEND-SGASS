from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.core.auth_dependencies import get_db, get_current_user
from app.controllers.asignacion_activo_controller import (
    obtener_asignaciones_usuario_actual,
    obtener_asignaciones_por_usuario,
)

from app.schemas.asignacion_activo_schema import (
    AsignacionActivoOutSchema,
    UsuarioAsignacionesOutSchema
)

router = APIRouter(
    dependencies=[Depends(get_current_user)]
)

# =========================================================
# 1. Asignaciones del USUARIO AUTENTICADO
# =========================================================
@router.get(
    "/me",
    response_model=List[AsignacionActivoOutSchema]
)
def listar_mis_asignaciones(
    user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Caso de uso:
    - Devuelve únicamente los activos asignados
      al usuario autenticado.
    - No incluye datos del usuario porque el frontend
      ya los conoce desde el contexto de sesión.
    """
    return obtener_asignaciones_usuario_actual(
        db=db,
        usuario_id=user.id
    )


# =========================================================
# 2. Asignaciones de OTRO USUARIO (usuario + activos)
# =========================================================
@router.get(
    "/usuarios/{usuario_id}",
    response_model=UsuarioAsignacionesOutSchema
)
def listar_asignaciones_de_usuario(
    usuario_id: int,
    user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Caso de uso:
    - Devuelve los datos del usuario consultado
      junto con sus activos asignados.
    - Aplica control de visibilidad jerárquico.
    - Diseñado para vistas tipo:
      lista de usuarios → detalle de usuario.
    """
    return obtener_asignaciones_por_usuario(
        db=db,
        usuario_id=usuario_id,
        usuario_actual=user
    )

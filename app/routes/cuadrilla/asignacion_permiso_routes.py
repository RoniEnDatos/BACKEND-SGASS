from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.controllers.cuadrilla.asignacion_permiso_controller import (
    list_permisos_habilitados_por_cuadrilla,
)
from app.schemas.cuadrilla.permisos_schema import CuadrillaPermisoOut

router = APIRouter()

@router.get(
    "/{cuadrillaId}",
    response_model=list[CuadrillaPermisoOut],
    summary="Listar permisos habilitados por cuadrilla",
    description="Retorna los tipos de permiso habilitados (activos) para una cuadrilla en base a cuadrilla_asignacion_permiso.",
)
def get_permisos_habilitados(
    cuadrillaId: int = Path(..., description="ID de la cuadrilla"),
    db: Session = Depends(get_db),
):
    return list_permisos_habilitados_por_cuadrilla(db, cuadrillaId)

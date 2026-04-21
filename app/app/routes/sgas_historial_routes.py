from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List

from app.controllers.sgas_historial_controller import (
    obtener_historial_reportes,
    obtener_detalle_reporte,
)
from app.schemas.sgas_historial_schema import (
    SgasReporteHistorialOutSchema,
    SgasReporteDetalleOutSchema,
)
from app.core.auth_dependencies import get_db, get_current_user

router = APIRouter(
    dependencies=[Depends(get_current_user)]
)


@router.get(
    "/historicoreportes",
    response_model=List[SgasReporteHistorialOutSchema]
)
def listar_historial_reportes(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    return obtener_historial_reportes(
        db=db,
        skip=skip,
        limit=limit
    )


@router.get(
    "/historicoreportes/{reporte_id}/detalle",
    response_model=SgasReporteDetalleOutSchema
)
def ver_detalle_reporte(
    reporte_id: int,
    db: Session = Depends(get_db)
):
    return obtener_detalle_reporte(
        db=db,
        reporte_id=reporte_id
    )
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.auth_dependencies import get_db, get_current_user
from app.controllers.inspeccion_reportes_historial_controller import (
    obtener_historial_general,
    obtener_mis_reportes,
    obtener_detalle_reporte
)

router = APIRouter(
    prefix="/reporteHistorial",
    tags=["Inspección - Reportes"],
    dependencies=[Depends(get_current_user)]
)

# ============================================================
# 1. HISTORIAL GENERAL (todos los reportes activos del sistema)
# ============================================================
@router.get("/")
def historial_general(
    estado: str | None = None,
    page: int = 1,
    limit: int = 10,
    user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return obtener_historial_general(
        db=db,
        usuario=user,
        estado=estado,
        page=page,
        limit=limit
    )

# ============================================================
# 2. MIS REPORTES (solo del usuario autenticado)
# ============================================================
@router.get("/misReportes")
def mis_reportes(
    user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return obtener_mis_reportes(db, user.id)

# ============================================================
# 3. DETALLE DEL REPORTE 
# ============================================================
@router.get("/{reporteId}/detalle")
def detalle_reporte(
    reporteId: int,
    user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return obtener_detalle_reporte(db, reporteId, user)


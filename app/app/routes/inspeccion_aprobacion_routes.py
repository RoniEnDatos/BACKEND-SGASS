# app/routes/inspeccion_aprobacion_routes.py

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.auth_dependencies import get_db, get_current_user
from app.controllers.inspeccion_aprobacion_controller import (
    obtener_pendientes_aprobador,
    aprobar_reporte,
    rechazar_reporte,
    obtener_historial_aprobador
)
from app.schemas.inspeccion_aprobacion_schema import RechazoSchema

# ============================================================
# ROUTER DE APROBACIÓN DE INSPECCIONES
# ============================================================

router = APIRouter(
    prefix="/aprobacion",
    tags=["Aprobación de Inspecciones"],
    dependencies=[Depends(get_current_user)]
)


# ============================================================
# 1. LISTAR REPORTES PENDIENTES PARA EL APROBADOR
# ============================================================
# Solo lectura
# Solo reportes en estado Pendiente
# ============================================================
@router.get("/pendientes")
def listar_pendientes(
    user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return obtener_pendientes_aprobador(
        db=db,
        aprobador_id=user.id
    )


# ============================================================
# 2. APROBAR REPORTE
# ============================================================
# - Solo si el reporte pertenece al aprobador
# - Solo si está en estado Pendiente
# - Cierra hallazgos si corresponde
# ============================================================
@router.post("/{id}/aprobar")
def aprobar(
    id: int,
    user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return aprobar_reporte(
        destinatario_id=id,
        aprobador_id=user.id,
        db=db
    )


# ============================================================
# 3. RECHAZAR REPORTE
# ============================================================
# - Solo si el reporte pertenece al aprobador
# - Solo si está en estado Pendiente
# - Registra motivo de rechazo
# ============================================================
@router.post("/{id}/rechazar")
def rechazar(
    id: int,
    payload: RechazoSchema,
    user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return rechazar_reporte(
        destinatario_id=id,
        payload=payload,
        aprobador_id=user.id,
        db=db
    )


# ============================================================
# 4. HISTORIAL COMPLETO DEL APROBADOR (PAGINADO)
# ============================================================
# Incluye:
# - Reportes aprobados
# - Reportes rechazados
# - Reportes pendientes
# ============================================================
@router.get("/historial")
def historial(
    estado: str | None = None,
    page: int = 1,
    limit: int = 10,
    user = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return obtener_historial_aprobador(
        db=db,
        aprobador_id=user.id,
        estado= estado,
        page=page,
        limit=limit
    )

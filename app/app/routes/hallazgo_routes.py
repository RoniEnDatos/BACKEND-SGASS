# app/routes/hallazgo_routes.py
# ============================================================
# RUTAS PARA GESTIÓN DE HALLAZGOS
#
# Prefijo real (en main.py):
#     app.include_router(hallazgo_router, prefix="/api")
#
# Por lo tanto, las rutas expuestas quedan:
#     PUT /api/hallazgo/{hallazgo_id}/marcarReemplazo
#     PUT /api/hallazgo/{hallazgo_id}/confirmarReemplazo
# ============================================================

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.auth_dependencies import get_db, get_current_user
from app.controllers.hallazgo_controller import (
    marcar_reemplazo_coordinador,
    confirmar_reemplazo_autor,
)
from app.schemas.hallazgo_schema import (
    MarcarReemplazoSchema,
    ConfirmarReemplazoSchema,
)

# Router con prefix interno "/hallazgo"
router = APIRouter(
    prefix="/hallazgo",
    tags=["Gestión de Hallazgos"],
    dependencies=[Depends(get_current_user)],
)


# ============================================================
# 1) COORDINADOR: Marcar gestión del hallazgo
#     - Puede indicar si requiere reemplazo o no.
#     - Si requiere reemplazo, crea nuevo EPP y asignación.
# ============================================================
@router.put("/{hallazgo_id}/marcarReemplazo")
def marcar_reemplazo_route(
    hallazgo_id: int,
    payload: MarcarReemplazoSchema,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return marcar_reemplazo_coordinador(hallazgo_id, payload, user, db)


# ============================================================
# 2) AUTOR DE INSPECCIÓN: Confirmar reemplazo
#     - Sube foto evidencia.
#     - Activa la nueva asignación.
# ============================================================
@router.put("/{hallazgo_id}/confirmarReemplazo")
def confirmar_reemplazo_route(
    hallazgo_id: int,
    payload: ConfirmarReemplazoSchema,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return confirmar_reemplazo_autor(hallazgo_id, payload, user, db)

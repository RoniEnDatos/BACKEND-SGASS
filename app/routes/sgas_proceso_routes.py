from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.controllers.sgas_proceso_controller import obtener_procesos_activos
from app.controllers.sgas_hoja_ruta_controller import obtener_hoja_ruta_por_proceso
from app.schemas.sgas_proceso_schema import SgasProcesoOutSchema
from app.schemas.sgas_hoja_ruta_schema import SgasHojaRutaOutSchema
from app.core.auth_dependencies import get_db, get_current_user

router = APIRouter(
    dependencies=[Depends(get_current_user)]
)


@router.get("/procesos", response_model=List[SgasProcesoOutSchema])
def listar_procesos(
    db: Session = Depends(get_db)
):
    return obtener_procesos_activos(db)


@router.get("/procesos/{proceso_id}/hojaruta", response_model=List[SgasHojaRutaOutSchema])
def listar_hoja_ruta_por_proceso(
    proceso_id: int,
    db: Session = Depends(get_db)
):
    return obtener_hoja_ruta_por_proceso(db, proceso_id)
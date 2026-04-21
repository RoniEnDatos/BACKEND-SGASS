from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.auth_dependencies import get_current_user, get_db

from app.controllers.inspeccion_controller import (
    obtener_tipos_inspeccion_usuario,
    obtener_catalogos_y_activos_por_tipo
)

router = APIRouter(
    tags=["Inspecciones"],
    dependencies=[Depends(get_current_user)]
)

# Tipos de inspección accesibles por el usuario
@router.get("/procesos")
def listar_procesos_inspeccion(
    user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return obtener_tipos_inspeccion_usuario(db, user.id)

# Catálogos + Activos asignados según el proceso
@router.get("/proceso/{tipoId}/catalogos-activos")
def listar_catalogos_y_activos(
    tipoId: int,
    user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return obtener_catalogos_y_activos_por_tipo(db, user.id, tipoId)

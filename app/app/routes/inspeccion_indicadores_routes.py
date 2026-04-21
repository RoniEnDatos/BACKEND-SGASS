from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.auth_dependencies import get_db, get_current_user
from app.controllers.inspeccion_indicadores_controller import (
    indicador_general,
    indicador_por_usuario,
    obtener_ubicaciones,
    indicador_certificaciones,
    obtener_hallazgos,  
)

router = APIRouter(
    prefix="/inspeccion/indicadores",
    tags=["Indicadores de Inspección"],
    dependencies=[Depends(get_current_user)]
)


# ---------------------------------------------------------
# Indicadores generales
# ---------------------------------------------------------
@router.get("/general")
def obtener_indicadores_generales(
    fechaInicio: str = None,
    fechaFin: str = None,
    usuarioId: int = None,
    db: Session = Depends(get_db)
):
    return indicador_general(db, fechaInicio, fechaFin, usuarioId)


# ---------------------------------------------------------
# Indicadores por usuario
# ---------------------------------------------------------
@router.get("/usuarios")
def obtener_indicadores_usuarios(
    fechaInicio: str = None,
    fechaFin: str = None,
    db: Session = Depends(get_db)
):
    return indicador_por_usuario(db, fechaInicio, fechaFin)


# ---------------------------------------------------------
# Ubicaciones de reportes (para mapa)
# ---------------------------------------------------------
@router.get("/reportes/ubicaciones")
def obtener_ubicaciones_reportes(
    fechaInicio: str = None,
    fechaFin: str = None,
    usuarioId: int = None,
    db: Session = Depends(get_db)
):
    return obtener_ubicaciones(db, fechaInicio, fechaFin, usuarioId)


# ---------------------------------------------------------
# Indicador de Certificaciones
# ---------------------------------------------------------
@router.get("/certificaciones")
def obtener_indicador_certificaciones(
    fechaInicio: str = None,
    fechaFin: str = None,
    usuarioId: int = None,
    db: Session = Depends(get_db)
):
    return indicador_certificaciones(db, fechaInicio, fechaFin, usuarioId)
# ---------------------------------------------------------
# Hallazgos con filtro
# ---------------------------------------------------------
@router.get("/hallazgos")
def listar_hallazgos(
    estado: str = "activo",
    fechaInicio: str = None,
    fechaFin: str = None,
    usuarioId: int = None,
    db: Session = Depends(get_db)
):
    return obtener_hallazgos(
        db=db,
        estado=estado,
        fechaInicio=fechaInicio,
        fechaFin=fechaFin,
        usuarioId=usuarioId
    )

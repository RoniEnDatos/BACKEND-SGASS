from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.core.auth_dependencies import get_db, get_current_user
from app.controllers.cuadrilla.me_controller import (
    get_cuadrilla_activa_de_usuario,
    get_integrantes_de_cuadrilla
)
from app.schemas.cuadrilla.me_schema import (
    CuadrillaMeOut,
    CuadrillaIntegranteOut
)

router = APIRouter(
    dependencies=[Depends(get_current_user)]
)


@router.get("/", response_model=CuadrillaMeOut)
def obtener_mi_cuadrilla(
    db: Session = Depends(get_db),
    usuario_actual=Depends(get_current_user),
):
    """
    Retorna información mínima para control de vistas:
    - Si el usuario tiene cuadrilla activa, devuelve su contexto.
    - Si no tiene, devuelve tieneCuadrilla=false.
    """

    rel = get_cuadrilla_activa_de_usuario(db, usuario_actual.id)

    if not rel or not rel.cuadrilla:
        return {
            "tieneCuadrilla": False,
            "cuadrillaId": None,
            "cuadrillaNombre": None,
        }

    return {
        "tieneCuadrilla": True,
        "cuadrillaId": rel.cuadrilla.id,
        "cuadrillaNombre": rel.cuadrilla.nombre,
    }


@router.get("/usuarios", response_model=List[CuadrillaIntegranteOut])
def obtener_usuarios_de_mi_cuadrilla(
    db: Session = Depends(get_db),
    usuario_actual=Depends(get_current_user),
):
    """
    Retorna integrantes activos de la cuadrilla del usuario autenticado,
    excluyendo al mismo usuario (quien pasa lista).
    """

    rel = get_cuadrilla_activa_de_usuario(db, usuario_actual.id)

    if not rel or not rel.cuadrilla:
        return []

    return get_integrantes_de_cuadrilla(
        db,
        rel.cuadrilla.id,
        exclude_user_id=usuario_actual.id
    )

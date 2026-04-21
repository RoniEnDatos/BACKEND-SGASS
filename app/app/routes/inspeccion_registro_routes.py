# app/routes/inspeccion_registro_routes.py

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.schemas.inspeccion_registro_schema import RegistroInspeccionSchema
from app.controllers.inspeccion_registro_controller import registrar_inspeccion
from app.core.auth_dependencies import get_db, get_current_user

router = APIRouter()


@router.post("/registrar")
def registrar_inspeccion_route(
    payload: RegistroInspeccionSchema,
    db: Session = Depends(get_db),
    user = Depends(get_current_user)
):
    return registrar_inspeccion(payload, db, user)

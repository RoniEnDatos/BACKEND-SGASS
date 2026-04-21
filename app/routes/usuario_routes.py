# app/routes/usuario_routes.py

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.controllers.usuario_controller import (
    registrar_usuario,
    obtener_usuarios,
    obtener_usuarios_por_mi_empresa
)
from app.schemas.usuario_schema import (
    UsuarioCreateSchema,
    UsuarioOutSchema,
    UsuarioEmpresaOutSchema
)
from app.core.auth_dependencies import get_db, get_current_user

router = APIRouter(
    dependencies=[Depends(get_current_user)]
)


@router.post("/", response_model=UsuarioOutSchema)
def crear_usuario(
    usuario: UsuarioCreateSchema,
    db: Session = Depends(get_db)
):
    return registrar_usuario(db, usuario)


@router.get("/", response_model=List[UsuarioOutSchema])
def listar_usuarios(
    db: Session = Depends(get_db),
    usuario_actual = Depends(get_current_user)  
):
    return obtener_usuarios(db, usuario_actual)

@router.get("/empresa", response_model=List[UsuarioEmpresaOutSchema])
def listar_usuarios_mi_empresa(
    db: Session = Depends(get_db),
    usuario_actual = Depends(get_current_user)
):
    """
    Retorna usuarios activos de la misma empresa del usuario autenticado.
    Se utiliza para el módulo de asistencia y reemplazos.
    """
    return obtener_usuarios_por_mi_empresa(db, usuario_actual)

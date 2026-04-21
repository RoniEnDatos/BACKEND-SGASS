from fastapi import APIRouter, Depends, Response, Request
from sqlalchemy.orm import Session

from app.schemas.login_schema import LoginSchema
from app.controllers.auth_controller import (
    login_usuario,
    obtener_usuario_actual,
    logout_usuario,
)
from app.core.auth_dependencies import get_db

router = APIRouter()


@router.post("/login")
def login(
    datos: LoginSchema,
    response: Response,
    db: Session = Depends(get_db)
):
    return login_usuario(db, datos)


@router.get("/me")
def me(
    request: Request,
    db: Session = Depends(get_db)
):
    return obtener_usuario_actual(request, db)


@router.post("/logout")
def logout():
    return logout_usuario()

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.controllers.area_controller import obtener_areas_activas
from app.controllers.sub_area_controller import obtener_sub_areas_por_area
from app.schemas.area_schema import AreaOutSchema
from app.schemas.sub_area_schema import SubAreaOutSchema
from app.core.auth_dependencies import get_db, get_current_user

router = APIRouter(
    dependencies=[Depends(get_current_user)]
)


@router.get("/", response_model=List[AreaOutSchema])
def listar_areas(
    db: Session = Depends(get_db)
):
    return obtener_areas_activas(db)


@router.get("/{area_id}/subareas", response_model=List[SubAreaOutSchema])
def listar_sub_areas_de_area(
    area_id: int,
    db: Session = Depends(get_db)
):
    return obtener_sub_areas_por_area(db, area_id)
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.area_model import ComArea
from app.models.sub_area_model import ComSubArea


def obtener_sub_areas_activas(db: Session):
    """
    Retorna todas las subáreas activas.
    """

    sub_areas = (
        db.query(ComSubArea)
        .filter(ComSubArea.activo == True)
        .order_by(ComSubArea.subArea.asc())
        .all()
    )

    resultado = []
    for sub_area in sub_areas:
        resultado.append({
            "id": sub_area.id,
            "areaId": sub_area.areaId,
            "subArea": sub_area.subArea,
        })

    return resultado


def obtener_sub_areas_por_area(db: Session, area_id: int):
    """
    Retorna las subáreas activas de un área específica.
    """

    area = (
        db.query(ComArea)
        .filter(ComArea.id == area_id)
        .filter(ComArea.activo == True)
        .first()
    )

    if not area:
        raise HTTPException(
            status_code=404,
            detail="Área no encontrada o inactiva"
        )

    sub_areas = (
        db.query(ComSubArea)
        .filter(ComSubArea.areaId == area_id)
        .filter(ComSubArea.activo == True)
        .order_by(ComSubArea.subArea.asc())
        .all()
    )

    resultado = []
    for sub_area in sub_areas:
        resultado.append({
            "id": sub_area.id,
            "areaId": sub_area.areaId,
            "subArea": sub_area.subArea,
        })

    return resultado
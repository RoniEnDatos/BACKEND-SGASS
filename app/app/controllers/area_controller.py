from sqlalchemy.orm import Session
from app.models.area_model import ComArea


def obtener_areas_activas(db: Session):
    """
    Retorna todas las áreas activas.
    """

    areas = (
        db.query(ComArea)
        .filter(ComArea.activo == True)
        .order_by(ComArea.area.asc())
        .all()
    )

    resultado = []
    for area in areas:
        resultado.append({
            "id": area.id,
            "empresaId": area.empresaId,
            "area": area.area,
        })

    return resultado
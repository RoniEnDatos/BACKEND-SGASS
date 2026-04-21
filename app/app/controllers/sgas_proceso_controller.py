from sqlalchemy.orm import Session

from app.models.sgas.sgas_proceso_model import SgasProceso


def obtener_procesos_activos(db: Session):
    """
    Retorna todos los procesos SGAS activos.
    """

    procesos = (
        db.query(SgasProceso)
        .filter(SgasProceso.activo == True)
        .order_by(SgasProceso.proceso.asc())
        .all()
    )

    resultado = []
    for proceso in procesos:
        resultado.append({
            "id": proceso.id,
            "proceso": proceso.proceso,
        })

    return resultado
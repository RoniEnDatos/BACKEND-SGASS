from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from app.models.sgas.sgas_proceso_model import SgasProceso
from app.models.sgas.sgas_hoja_ruta_model import SgasHojaRuta
from app.models.sgas.sgas_hoja_ruta_opcion_model import SgasHojaRutaOpcion


def obtener_hoja_ruta_por_proceso(db: Session, proceso_id: int):
    """
    Retorna la hoja de ruta activa de un proceso SGAS específico,
    incluyendo tipo de input y opciones activas.
    """

    proceso = (
        db.query(SgasProceso)
        .filter(SgasProceso.id == proceso_id)
        .filter(SgasProceso.activo == True)
        .first()
    )

    if not proceso:
        raise HTTPException(
            status_code=404,
            detail="Proceso no encontrado o inactivo"
        )

    hojas_ruta = (
        db.query(SgasHojaRuta)
        .options(
            joinedload(SgasHojaRuta.tipo_input),
            joinedload(SgasHojaRuta.opciones)
        )
        .filter(SgasHojaRuta.procesoId == proceso_id)
        .filter(SgasHojaRuta.activo == True)
        .order_by(SgasHojaRuta.id.asc())
        .all()
    )

    resultado = []
    for item in hojas_ruta:
        opciones_activas = [
            {
                "id": opcion.id,
                "opcion": opcion.opcion
            }
            for opcion in item.opciones
            if opcion.activo is True
        ]

        resultado.append({
            "id": item.id,
            "procesoId": item.procesoId,
            "pregunta": item.pregunta,
            "cantidadFoto": item.cantidadFoto,
            "tipoInput": {
                "id": item.tipo_input.id,
                "nombre": item.tipo_input.nombre,
                "tipoHTML": item.tipo_input.tipoHTML,
                "descripcion": item.tipo_input.descripcion,
            },
            "opciones": opciones_activas
        })

    return resultado
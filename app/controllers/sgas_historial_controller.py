from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from app.models.sgas.sgas_reporte_model import SgasReporte
from app.models.sgas.sgas_reporte_detalle_model import SgasReporteDetalle
from app.models.sgas.sgas_reporte_foto_model import SgasReporteFoto


# ==========================================================
# OBTENER HISTORIAL DE REPORTES SGAS
# ==========================================================
def obtener_historial_reportes(
    db: Session,
    skip: int = 0,
    limit: int = 100
):
    """
    Retorna el listado general de reportes SGAS.
    """

    reportes = (
        db.query(SgasReporte)
        .options(
            joinedload(SgasReporte.usuario),
            joinedload(SgasReporte.proceso),
            joinedload(SgasReporte.sub_area),
            joinedload(SgasReporte.detalles),
            joinedload(SgasReporte.fotos),
        )
        .filter(SgasReporte.activo == True)
        .order_by(SgasReporte.fechaRegistro.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    resultado = []

    for reporte in reportes:
        usuario_nombre = None
        if reporte.usuario:
            nombre = getattr(reporte.usuario, "nombre", "") or ""
            apellidos = getattr(reporte.usuario, "apellidos", "") or ""
            usuario_nombre = f"{nombre} {apellidos}".strip()

        proceso_nombre = None
        if reporte.proceso:
            proceso_nombre = getattr(reporte.proceso, "proceso", None)

        sub_area_nombre = None
        if reporte.sub_area:
            sub_area_nombre = getattr(reporte.sub_area, "subArea", None)
            if not sub_area_nombre:
                sub_area_nombre = getattr(reporte.sub_area, "nombre", None)

        resultado.append({
            "id": reporte.id,
            "usuarioId": reporte.usuarioId,
            "usuarioNombre": usuario_nombre,
            "procesoId": reporte.procesoId,
            "procesoNombre": proceso_nombre,
            "subAreaId": reporte.subAreaId,
            "subAreaNombre": sub_area_nombre,
            "latitud": float(reporte.latitud) if reporte.latitud is not None else None,
            "longitud": float(reporte.longitud) if reporte.longitud is not None else None,
            "fechaRegistro": reporte.fechaRegistro,
            "activo": reporte.activo,
            "totalRespuestas": len(reporte.detalles or []),
            "totalFotos": len(reporte.fotos or []),
        })

    return resultado


# ==========================================================
# OBTENER DETALLE DE UN REPORTE SGAS
# ==========================================================
def obtener_detalle_reporte(
    db: Session,
    reporte_id: int
):
    """
    Retorna la cabecera del reporte, sus respuestas y sus fotos.
    """

    reporte = (
        db.query(SgasReporte)
        .options(
            joinedload(SgasReporte.usuario),
            joinedload(SgasReporte.proceso),
            joinedload(SgasReporte.sub_area),
            joinedload(SgasReporte.detalles).joinedload(SgasReporteDetalle.pregunta),
            joinedload(SgasReporte.fotos).joinedload(SgasReporteFoto.pregunta),
        )
        .filter(
            SgasReporte.id == reporte_id,
            SgasReporte.activo == True
        )
        .first()
    )

    if not reporte:
        raise HTTPException(
            status_code=404,
            detail="Reporte no encontrado"
        )

    usuario_nombre = None
    if reporte.usuario:
        nombre = getattr(reporte.usuario, "nombre", "") or ""
        apellidos = getattr(reporte.usuario, "apellidos", "") or ""
        usuario_nombre = f"{nombre} {apellidos}".strip()

    proceso_nombre = None
    if reporte.proceso:
        proceso_nombre = getattr(reporte.proceso, "proceso", None)

    sub_area_nombre = None
    if reporte.sub_area:
        sub_area_nombre = getattr(reporte.sub_area, "subArea", None)
        if not sub_area_nombre:
            sub_area_nombre = getattr(reporte.sub_area, "nombre", None)

    detalles = []
    for detalle in reporte.detalles or []:
        detalles.append({
            "id": detalle.id,
            "reporteId": detalle.reporteId,
            "preguntaId": detalle.preguntaId,
            "pregunta": detalle.pregunta.pregunta if detalle.pregunta else None,
            "respuesta": detalle.respuesta,
        })

    fotos = []
    for foto in reporte.fotos or []:
        fotos.append({
            "id": foto.id,
            "reporteId": foto.reporteId,
            "preguntaId": foto.preguntaId,
            "pregunta": foto.pregunta.pregunta if foto.pregunta else None,
            "foto": foto.foto,
        })

    return {
        "id": reporte.id,
        "usuarioId": reporte.usuarioId,
        "usuarioNombre": usuario_nombre,
        "procesoId": reporte.procesoId,
        "procesoNombre": proceso_nombre,
        "subAreaId": reporte.subAreaId,
        "subAreaNombre": sub_area_nombre,
        "latitud": float(reporte.latitud) if reporte.latitud is not None else None,
        "longitud": float(reporte.longitud) if reporte.longitud is not None else None,
        "fechaRegistro": reporte.fechaRegistro,
        "activo": reporte.activo,
        "detalles": detalles,
        "fotos": fotos,
    }
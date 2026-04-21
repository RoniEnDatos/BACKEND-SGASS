# app/controllers/inspeccion_aprobacion_controller.py

from datetime import datetime
from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from app.models.activosEpps.act_reporte_model import ActReporte
from app.models.activosEpps.act_reporte_destinatario_model import ActReporteDestinatario
from app.models.activosEpps.act_reporte_hallazgo_gestion_model import ActReporteHallazgoGestion
from app.schemas.inspeccion_aprobacion_schema import RechazoSchema
from app.common.pagination import paginate


# ============================================================
# 1. LISTAR SOLO LOS REPORTES PENDIENTES PARA ESTE APROBADOR
# ============================================================
def obtener_pendientes_aprobador(
    db: Session,
    aprobador_id: int,
    page: int = 1,
    limit: int = 10
):
    """
    Devuelve los reportes pendientes asignados al aprobador.
    Aplica paginación estándar.
    """

    query = (
        db.query(ActReporteDestinatario)
        .join(ActReporte)
        .filter(
            ActReporteDestinatario.usuarioDestinoId == aprobador_id,
            ActReporteDestinatario.activo == True,
            ActReporte.activo == True,
            ActReporte.reporteEstadoId == 1    # SOLO PENDIENTES
        )
        .options(
            joinedload(ActReporteDestinatario.reporte).joinedload(ActReporte.usuario),
            joinedload(ActReporteDestinatario.reporte).joinedload(ActReporte.tipo_inspeccion),
        )
        .order_by(ActReporte.id.desc())
    )

    paginated = paginate(query, page, limit)

    resultado = []
    for reg in paginated["data"]:
        r = reg.reporte

        resultado.append({
            "id": reg.id,   # id del destinatario
            "reporteId": r.id,
            "tipoInspeccionId": r.tipoInspeccionId,
            "tipoInspeccionNombre": r.tipo_inspeccion.nombre,
            "estadoReporte": r.estado.nombre,
            "fechaInspeccion": r.fechaInspeccion,
            "usuarioInspNombre": f"{r.usuario.nombre} {r.usuario.apellidos}",
            "observacionGeneral": r.observacionGeneral,
            "fechaEnvio": reg.fechaEnvio,
            "puedeAprobar": True
        })

    return {
        "data": resultado,
        "pagination": paginated["pagination"]
    }


# ============================================================
# 2. APROBAR REPORTE (CIERRA HALLAZGO SI LO TIENE)
# ============================================================
def aprobar_reporte(destinatario_id: int, aprobador_id: int, db: Session):

    reg = (
        db.query(ActReporteDestinatario)
        .filter(
            ActReporteDestinatario.id == destinatario_id,
            ActReporteDestinatario.usuarioDestinoId == aprobador_id,
            ActReporteDestinatario.activo == True
        )
        .first()
    )

    if not reg:
        raise HTTPException(404, "Este reporte no pertenece a tu bandeja.")

    reporte = db.query(ActReporte).filter_by(id=reg.reporteId).first()

    if reporte.reporteEstadoId != 1:
        raise HTTPException(400, "Solo se pueden aprobar reportes en estado Pendiente.")

    # Aprobación
    reporte.reporteEstadoId = 3   # Aprobado
    reg.fechaRevision = datetime.now()

    # =====================================================
    # SI EL REPORTE TIENE HALLAZGO EN ESTADO 5 → CERRARLO
    # =====================================================
    hallazgos = (
        db.query(ActReporteHallazgoGestion)
        .filter(
            ActReporteHallazgoGestion.reporteId == reporte.id,
            ActReporteHallazgoGestion.estadoActualId == 5,
            ActReporteHallazgoGestion.activo == True
        )
        .all()
    )

    for h in hallazgos:
        h.estadoActualId = 6        # Cerrado
        h.fechaCierre = datetime.now()
        h.responsableId = aprobador_id

    db.commit()
    return {"message": "Reporte aprobado correctamente."}


# ============================================================
# 3. RECHAZAR REPORTE
# ============================================================
def rechazar_reporte(
    destinatario_id: int,
    payload: RechazoSchema,
    aprobador_id: int,
    db: Session
):

    reg = (
        db.query(ActReporteDestinatario)
        .filter(
            ActReporteDestinatario.id == destinatario_id,
            ActReporteDestinatario.usuarioDestinoId == aprobador_id,
            ActReporteDestinatario.activo == True
        )
        .first()
    )

    if not reg:
        raise HTTPException(404, "Este reporte no pertenece a tu bandeja.")

    reporte = db.query(ActReporte).filter_by(id=reg.reporteId).first()

    if reporte.reporteEstadoId != 1:
        raise HTTPException(400, "Solo se pueden rechazar reportes en estado Pendiente.")

    reporte.reporteEstadoId = 4  # Rechazado

    reg.motivoRechazo = payload.motivo
    reg.fechaRevision = datetime.now()

    db.commit()
    return {"message": "Reporte rechazado correctamente."}


# ============================================================
# 4. HISTORIAL COMPLETO DEL APROBADOR
# ============================================================
def obtener_historial_aprobador(
    db: Session,
    aprobador_id: int,
    estado: str | None = None,
    page: int = 1,
    limit: int = 10
):
    """
    Devuelve el historial completo del aprobador.
    Permite filtrar por estado usando la tabla reporte_estado.
    """

    query = (
        db.query(ActReporteDestinatario)
        .join(ActReporte)
        .filter(
            ActReporteDestinatario.usuarioDestinoId == aprobador_id,
            ActReporteDestinatario.activo == True,
            ActReporte.activo == True
        )
        .options(
            joinedload(ActReporteDestinatario.reporte).joinedload(ActReporte.usuario),
            joinedload(ActReporteDestinatario.reporte).joinedload(ActReporte.tipo_inspeccion),
        )
        .order_by(ActReporte.id.desc())
    )

    # ============================================================
    # FILTRADO POR ESTADO (ANTES DE PAGINAR)
    # ============================================================
    if estado:
        query = query.filter(
            ActReporte.estado.has(nombre=estado)
        )

    # ============================================================
    # PAGINACIÓN
    # ============================================================
    paginated = paginate(query, page, limit)

    resultado = []
    for reg in paginated["data"]:
        r = reg.reporte

        resultado.append({
            "id": reg.id,
            "reporteId": r.id,
            "tipoInspeccionId": r.tipoInspeccionId,
            "tipoInspeccionNombre": r.tipo_inspeccion.nombre,
            "estadoReporte": r.estado.nombre,
            "fechaInspeccion": r.fechaInspeccion,
            "fechaEnvio": reg.fechaEnvio,
            "fechaRevision": reg.fechaRevision,
            "motivoRechazo": reg.motivoRechazo,
            "usuarioInspNombre": f"{r.usuario.nombre} {r.usuario.apellidos}",
            "observacionGeneral": r.observacionGeneral,
            "puedeAprobar": (r.reporteEstadoId == 1)
        })

    return {
        "data": resultado,
        "pagination": paginated["pagination"]
    }

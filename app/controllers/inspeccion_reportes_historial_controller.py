# app/controllers/inspeccion_reportes_historial_controller.py

from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException

from app.models.activosEpps.act_reporte_model import ActReporte
from app.models.activosEpps.act_reporte_detalle_model import ActReporteDetalle
from app.models.activosEpps.act_reporte_foto_model import ActReporteFoto
from app.models.activosEpps.act_reporte_destinatario_model import ActReporteDestinatario
from app.models.activosEpps.act_registro_activo_empresa_model import ActRegistroActivoEmpresa

from app.models.activosEpps.act_reporte_hallazgo_gestion_model import ActReporteHallazgoGestion
from app.models.activosEpps.reporte_hallazgo_estado_model import ReporteHallazgoEstado

from app.services.inspeccion_visibilidad_service import obtener_reportes_visibles
from app.models.usuario_model import ComUsuario
from app.common.pagination import paginate
from sqlalchemy import exists


# ============================================================
# 1. HISTORIAL GENERAL
# ============================================================
def obtener_historial_general(
    db: Session,
    usuario: ComUsuario,
    estado: str | None = None,
    page: int = 1,
    limit: int = 10
):
    # --------------------------------------------------------
    # 1. Obtener IDs visibles según reglas de negocio
    # --------------------------------------------------------
    ids_visibles = obtener_reportes_visibles(db, usuario)

    # --------------------------------------------------------
    # 2. Query base (SIN ejecutar)
    # --------------------------------------------------------
    query = (
        db.query(ActReporte)
        .filter(
            ActReporte.id.in_(ids_visibles),
            ActReporte.activo == True
        )
        .options(
            joinedload(ActReporte.usuario),
            joinedload(ActReporte.tipo_inspeccion),
            joinedload(ActReporte.estado),
            joinedload(ActReporte.fotos),
            joinedload(ActReporte.destinatarios)
                .joinedload(ActReporteDestinatario.usuario_destino)
        )
        .order_by(ActReporte.fechaInspeccion.desc())
    )
    if estado:
        query = query.filter(
             ActReporte.estado.has(nombre= estado)
    )


    # --------------------------------------------------------
    # 3. Aplicar paginación estándar
    # --------------------------------------------------------
    paginated = paginate(query, page, limit)

    # --------------------------------------------------------
    # 4. Formatear resultados
    # --------------------------------------------------------
    resultado = []

    for r in paginated["data"]:
        dest = r.destinatarios[0] if r.destinatarios else None

        resultado.append({
            "id": r.id,
            "inspector": f"{r.usuario.nombre} {r.usuario.apellidos}",
            "tipoInspeccionId": r.tipoInspeccionId,
            "tipoInspeccionNombre": r.tipo_inspeccion.nombre,
            "fechaInspeccion": r.fechaInspeccion,
            "observacionGeneral": r.observacionGeneral,
            "totalFotos": len(r.fotos),

            "estado": r.estado.nombre,
            "motivoRechazo": dest.motivoRechazo if r.reporteEstadoId == 4 else None,
            "fechaRevision": dest.fechaRevision if dest else None,

            "aprobador": (
                f"{dest.usuario_destino.nombre} {dest.usuario_destino.apellidos}"
                if dest else None
            )
        })

    # --------------------------------------------------------
    # 5. Respuesta estándar paginada
    # --------------------------------------------------------
    return {
        "data": resultado,
        "pagination": paginated["pagination"]
    }

# ============================================================
# 2. MIS REPORTES
# ============================================================
def obtener_mis_reportes(db: Session, usuario_id: int):

    reportes = (
        db.query(ActReporte)
        .filter(ActReporte.usuarioId == usuario_id, ActReporte.activo == True)
        .options(
            joinedload(ActReporte.tipo_inspeccion),
            joinedload(ActReporte.estado),
            joinedload(ActReporte.fotos),
            joinedload(ActReporte.destinatarios)
                .joinedload(ActReporteDestinatario.usuario_destino)
        )
        .order_by(ActReporte.fechaInspeccion.desc())
        .all()
    )

    resultado = []

    for r in reportes:
        dest = r.destinatarios[0] if r.destinatarios else None

        resultado.append({
            "id": r.id,
            "tipoInspeccionId": r.tipoInspeccionId,
            "tipoInspeccionNombre": r.tipo_inspeccion.nombre,
            "fechaInspeccion": r.fechaInspeccion,
            "observacionGeneral": r.observacionGeneral,
            "totalFotos": len(r.fotos),

            "estado": r.estado.nombre,
            "motivoRechazo": dest.motivoRechazo if r.reporteEstadoId == 4 else None,
            "fechaRevision": dest.fechaRevision if dest else None,
            "aprobador": (
                f"{dest.usuario_destino.nombre} {dest.usuario_destino.apellidos}"
                if dest else None
            )
        })

    return resultado



# ============================================================
# 3. DETALLE DEL REPORTE (CON HALLAZGOS)
# ============================================================
def obtener_detalle_reporte(db: Session, reporte_id: int, usuario: ComUsuario):

    # -------- VISIBILIDAD --------
    ids_visibles = obtener_reportes_visibles(db, usuario)
    if reporte_id not in ids_visibles:
        raise HTTPException(status_code=403, detail="No autorizado para ver este reporte")

    # -------- CONSULTAR REPORTE --------
    reporte = (
        db.query(ActReporte)
        .filter(ActReporte.id == reporte_id, ActReporte.activo == True)
        .options(
            joinedload(ActReporte.usuario),
            joinedload(ActReporte.tipo_inspeccion),
            joinedload(ActReporte.estado),

            joinedload(ActReporte.detalles)
                .joinedload(ActReporteDetalle.registro_activo)
                .joinedload(ActRegistroActivoEmpresa.catalogo),

            joinedload(ActReporte.detalles)
                .joinedload(ActReporteDetalle.pregunta),

            joinedload(ActReporte.fotos)
                .joinedload(ActReporteFoto.registro_activo)
                .joinedload(ActRegistroActivoEmpresa.catalogo),

            joinedload(ActReporte.destinatarios)
                .joinedload(ActReporteDestinatario.usuario_destino),
        )
        .first()
    )

    if not reporte:
        raise HTTPException(status_code=404, detail="Reporte no encontrado")

    # -------- FORMATEAR DETALLES --------
    detalles_format = []
    for d in reporte.detalles:
        reg = d.registro_activo
        cat = reg.catalogo if reg else None

        detalles_format.append({
            "registroActivoId": d.registroActivoId,
            "pregunta": d.pregunta.nombre,
            "respuesta": "SI" if d.respuesta else "NO",
            "diasVencimiento": d.diasVencimiento,
            "catalogoActivoId": cat.id if cat else None,
            "catalogoNombre": cat.nombreCatalogo if cat else None
        })

    # -------- FORMATEAR FOTOS --------
    fotos_format = []
    for f in reporte.fotos:
        reg = f.registro_activo
        cat = reg.catalogo if reg else None

        fotos_format.append({
            "foto": f"/uploads/fotos/{f.fotoRuta}",
            "registroActivoId": f.registroActivoId,
            "catalogoActivoId": cat.id if cat else None,
            "catalogoNombre": cat.nombreCatalogo if cat else None
        })

    # -------- HALLAZGOS ASOCIADOS --------
    hallazgos = (
        db.query(ActReporteHallazgoGestion)
        .filter(ActReporteHallazgoGestion.reporteId == reporte_id)
        .options(
            joinedload(ActReporteHallazgoGestion.estado_actual),
            joinedload(ActReporteHallazgoGestion.registro_activo)
                .joinedload(ActRegistroActivoEmpresa.catalogo),
            joinedload(ActReporteHallazgoGestion.responsable)
        )
        .all()
    )

    hallazgos_format = []

    for h in hallazgos:

        epp = h.registro_activo
        catalogo = epp.catalogo if epp else None

        responsable = h.responsable
        responsable_nombre = (
            f"{responsable.nombre} {responsable.apellidos}"
            if responsable else None
        )

        hallazgos_format.append({
            "id": h.id,
            "reporteId": h.reporteId,

            "registroActivoId": h.registroActivoId,
            "eppCatalogoId": catalogo.id if catalogo else None,
            "eppNombre": catalogo.nombreCatalogo if catalogo else None,
            "eppCodigoEmpresa": epp.codigoEmpresa if epp else None,
            "eppSerieFabricante": epp.serieFabricante if epp else None,

            "estadoActualId": h.estadoActualId,
            "estado": h.estado_actual.nombre if h.estado_actual else None,

            "responsableId": h.responsableId,
            "responsableNombre": responsable_nombre,

            "requiereReemplazo": h.requiereReemplazo,
            "numeroReserva": h.numeroReserva,
            "evidenciaFotoUrl": h.evidenciaFotoUrl,
            "reemplazoAsignacionId": h.reemplazoAsignacionId,
            "descripcionAsignacionId": h.descripcionNoRequiereReemplazo,
            "fechaCierre": h.fechaCierre
        })

    dest = reporte.destinatarios[0] if reporte.destinatarios else None

    return {
        "id": reporte.id,
        "tipoInspeccionId": reporte.tipoInspeccionId,
        "tipoInspeccionNombre": reporte.tipo_inspeccion.nombre,
        "inspector": f"{reporte.usuario.nombre} {reporte.usuario.apellidos}",
        "fechaInspeccion": reporte.fechaInspeccion,
        "observacionGeneral": reporte.observacionGeneral,
        "latitud": reporte.latitud,
        "longitud": reporte.longitud,

        "estado": reporte.estado.nombre,
        "motivoRechazo": dest.motivoRechazo if reporte.reporteEstadoId == 4 else None,
        "fechaRevision": dest.fechaRevision if dest else None,
        "aprobador": (
            f"{dest.usuario_destino.nombre} {dest.usuario_destino.apellidos}"
            if dest else None
        ),

        "detalles": detalles_format,
        "fotos": fotos_format,
        "hallazgos": hallazgos_format,
    }

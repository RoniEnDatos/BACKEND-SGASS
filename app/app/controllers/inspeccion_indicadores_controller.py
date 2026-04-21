from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta

# =======================
# MODELOS
# =======================
from app.models.activosEpps.act_reporte_model import ActReporte
from app.models.activosEpps.act_reporte_hallazgo_gestion_model import ActReporteHallazgoGestion
from app.models.usuario_model import ComUsuario
from app.models.activosEpps.act_asignacion_usuario_model import ActAsignacionUsuario
from app.models.activosEpps.act_registro_activo_empresa_model import ActRegistroActivoEmpresa
from app.models.activosEpps.act_certificacion_activo_model import ActCertificacionActivo


# ============================================================
# UTILIDAD PARA PARSEAR FECHAS
# ============================================================
def parse_date(value):
    """
    Convierte un string 'YYYY-MM-DD' a datetime.
    Retorna None si viene vacío o con formato inválido.
    """
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d")
    except Exception:
        return None


# ============================================================
# INDICADOR GENERAL
# ============================================================
def indicador_general(db: Session, fechaInicio=None, fechaFin=None, usuarioId=None):
    """
    Indicador general del módulo de inspecciones.
    - Los reportes se filtran por fecha y usuario.
    - Los hallazgos no se filtran por fecha (no hay campo de fecha de creación).
    """

    # Normalización de fechas
    f_inicio = parse_date(fechaInicio)
    f_fin = parse_date(fechaFin)
    if f_fin:
        # Fin de día inclusivo: se usa día siguiente a las 00:00 y comparación "<"
        f_fin = f_fin + timedelta(days=1)

    # 1. Base: solo reportes activos
    q_reportes = db.query(ActReporte).filter(ActReporte.activo == 1)

    # Filtros por fecha
    if f_inicio:
        q_reportes = q_reportes.filter(ActReporte.fechaInspeccion >= f_inicio)
    if f_fin:
        q_reportes = q_reportes.filter(ActReporte.fechaInspeccion < f_fin)

    # Filtro por usuario (técnico que realizó la inspección)
    if usuarioId:
        q_reportes = q_reportes.filter(ActReporte.usuarioId == usuarioId)

    # 2. Métricas de reportes
    total = q_reportes.count()
    pendientes = q_reportes.filter(ActReporte.reporteEstadoId == 1).count()
    en_hallazgo = q_reportes.filter(ActReporte.reporteEstadoId == 2).count()
    aprobados = q_reportes.filter(ActReporte.reporteEstadoId == 3).count()
    rechazados = q_reportes.filter(ActReporte.reporteEstadoId == 4).count()

    # 3. Hallazgos (no se filtra por fecha)
    q_h = db.query(ActReporteHallazgoGestion).filter(
        ActReporteHallazgoGestion.activo == 1
    )

    # 4. Métricas de hallazgos
    reportes_hallazgo = q_h.distinct(ActReporteHallazgoGestion.reporteId).count()

    reportes_hallazgo_cerrados = (
        q_h.filter(ActReporteHallazgoGestion.estadoActualId == 6)
        .distinct(ActReporteHallazgoGestion.reporteId)
        .count()
    )

    reportes_hallazgo_pendientes = reportes_hallazgo - reportes_hallazgo_cerrados

    activos_involucrados = q_h.distinct(
        ActReporteHallazgoGestion.registroActivoId
    ).count()

    activos_cerrados_con = q_h.filter(
        ActReporteHallazgoGestion.estadoActualId == 6,
        ActReporteHallazgoGestion.requiereReemplazo == 1
    ).count()

    activos_cerrados_sin = q_h.filter(
        ActReporteHallazgoGestion.estadoActualId == 6,
        ActReporteHallazgoGestion.requiereReemplazo == 0
    ).count()

    activos_en_gestion = q_h.filter(
        ActReporteHallazgoGestion.estadoActualId != 6
    ).count()

    # 5. Respuesta final
    return {
        "reportes": {
            "total": total,
            "pendientes": pendientes,
            "enHallazgo": en_hallazgo,
            "aprobados": aprobados,
            "rechazados": rechazados,
        },
        "hallazgos": {
            "reportesHallazgos": reportes_hallazgo,
            "reportesHallazgosCerrados": reportes_hallazgo_cerrados,
            "reportesHallazgosPendientes": reportes_hallazgo_pendientes,
            "activosInvolucrados": activos_involucrados,
            "activosEnGestion": activos_en_gestion,
            "activosCerradosConReemplazo": activos_cerrados_con,
            "activosCerradosSinReemplazo": activos_cerrados_sin,
        }
    }


# ============================================================
# INDICADOR POR USUARIO
# ============================================================
def indicador_por_usuario(db: Session, fechaInicio=None, fechaFin=None):
    """
    Devuelve métricas por cada usuario activo:
    - Cantidad de reportes por estado (pendiente, hallazgo, aprobado, rechazado)
    - Hallazgos y activos asociados
    """

    # Normalización de fechas
    f_inicio = parse_date(fechaInicio)
    f_fin = parse_date(fechaFin)
    if f_fin:
        f_fin = f_fin + timedelta(days=1)

    filtros = []
    if f_inicio:
        filtros.append(ActReporte.fechaInspeccion >= f_inicio)
    if f_fin:
        filtros.append(ActReporte.fechaInspeccion < f_fin)

    usuarios = db.query(ComUsuario).filter(ComUsuario.activo == True).all()
    resultado = []

    for u in usuarios:
        # 1. Reportes del usuario (solo activos)
        q_user = db.query(ActReporte).filter(
            ActReporte.usuarioId == u.id,
            ActReporte.activo == 1,
            *filtros
        )

        total = q_user.count()
        if total == 0:
            # Si el usuario no tiene reportes en el rango, se omite
            continue

        pendientes = q_user.filter(ActReporte.reporteEstadoId == 1).count()
        en_hallazgo = q_user.filter(ActReporte.reporteEstadoId == 2).count()
        aprobados = q_user.filter(ActReporte.reporteEstadoId == 3).count()
        rechazados = q_user.filter(ActReporte.reporteEstadoId == 4).count()

        # 2. Hallazgos asociados al usuario
        q_h = (
            db.query(ActReporteHallazgoGestion)
            .join(ActReporte, ActReporteHallazgoGestion.reporteId == ActReporte.id)
            .filter(
                ActReporte.usuarioId == u.id,
                ActReporteHallazgoGestion.activo == 1,
                *filtros
            )
        )

        activos_involucrados = q_h.distinct(
            ActReporteHallazgoGestion.registroActivoId
        ).count()

        activos_cerrados_con = q_h.filter(
            ActReporteHallazgoGestion.estadoActualId == 6,
            ActReporteHallazgoGestion.requiereReemplazo == True
        ).count()

        activos_cerrados_sin = q_h.filter(
            ActReporteHallazgoGestion.estadoActualId == 6,
            ActReporteHallazgoGestion.requiereReemplazo == False
        ).count()

        activos_en_gestion = q_h.filter(
            ActReporteHallazgoGestion.estadoActualId != 6
        ).count()

        resultado.append({
            "usuarioId": u.id,
            "usuarioNombre": f"{u.nombre} {u.apellidos}",
            "reportes": {
                "total": total,
                "pendientes": pendientes,
                "enHallazgo": en_hallazgo,
                "aprobados": aprobados,
                "rechazados": rechazados,
            },
            "hallazgos": {
                "activosInvolucrados": activos_involucrados,
                "activosEnGestion": activos_en_gestion,
                "activosCerradosConReemplazo": activos_cerrados_con,
                "activosCerradosSinReemplazo": activos_cerrados_sin,
            }
        })

    return resultado


# ============================================================
# UBICACIONES DE REPORTES
# ============================================================
def obtener_ubicaciones(db: Session, fechaInicio=None, fechaFin=None, usuarioId=None):
    """
    Devuelve reportes activos con coordenadas válidas.
    Se usa para alimentar el mapa de inspecciones.
    """

    f_inicio = parse_date(fechaInicio)
    f_fin = parse_date(fechaFin)
    if f_fin:
        f_fin = f_fin + timedelta(days=1)

    q = db.query(ActReporte).filter(ActReporte.activo == 1)

    if f_inicio:
        q = q.filter(ActReporte.fechaInspeccion >= f_inicio)
    if f_fin:
        q = q.filter(ActReporte.fechaInspeccion < f_fin)
    if usuarioId:
        q = q.filter(ActReporte.usuarioId == usuarioId)

    q = q.filter(
        ActReporte.latitud.isnot(None),
        ActReporte.longitud.isnot(None)
    )

    datos = []
    for r in q.all():
        datos.append({
            "reporteId": r.id,
            "usuarioId": r.usuarioId,
            "usuarioNombre": f"{r.usuario.nombre} {r.usuario.apellidos}",
            "fechaInspeccion": r.fechaInspeccion,
            "latitud": r.latitud,
            "longitud": r.longitud,
            "observacion": r.observacionGeneral
        })

    return datos


# ============================================================
# INDICADOR DE CERTIFICACIONES DE EPP
# ============================================================
def indicador_certificaciones(db: Session, fechaInicio=None, fechaFin=None, usuarioId=None):
    """
    Consolida el estado de certificaciones de los EPP asignados:
    - Vigentes
    - Próximo a vencer (<= 30 días)
    - Vencidas
    Basado en asignaciones activas y certificaciones activas.
    """

    hoy = datetime.now().date()
    limite = hoy + timedelta(days=30)

    q = (
        db.query(ActAsignacionUsuario)
        .join(ActRegistroActivoEmpresa, ActAsignacionUsuario.registroActivoId == ActRegistroActivoEmpresa.id)
        .join(ActCertificacionActivo, ActCertificacionActivo.registroActivoId == ActRegistroActivoEmpresa.id)
        .join(ComUsuario, ComUsuario.id == ActAsignacionUsuario.usuarioId)
        .filter(
            ActAsignacionUsuario.activo == True,
            ActCertificacionActivo.activo == True
        )
    )

    if usuarioId:
        q = q.filter(ActAsignacionUsuario.usuarioId == usuarioId)

    # Para certificaciones la columna suele ser DATE, por lo que <= funciona bien
    if fechaInicio:
        f_inicio = parse_date(fechaInicio)
        if f_inicio:
            q = q.filter(ActCertificacionActivo.fechaCertificacion >= f_inicio.date())

    if fechaFin:
        f_fin = parse_date(fechaFin)
        if f_fin:
            q = q.filter(ActCertificacionActivo.fechaCertificacion <= f_fin.date())

    resultado = {}

    for asignacion in q.all():
        usuario = asignacion.usuario
        registro = asignacion.registro_activo
        cert = registro.certificaciones[0] if registro.certificaciones else None

        if not cert:
            continue

        catalogo_nombre = registro.catalogo.nombreCatalogo if registro.catalogo else "Sin catálogo"

        nombre_usuario = f"{usuario.nombre} {usuario.apellidos}"

        if nombre_usuario not in resultado:
            resultado[nombre_usuario] = {
                "usuarioId": usuario.id,
                "usuarioNombre": nombre_usuario,
                "certificacionesTotal": 0,
                "vigentes": 0,
                "proximoVencer": 0,
                "vencidas": 0,
                "detalle": []
            }

        fecha_venc = cert.fechaVencimiento
        dias_restantes = (fecha_venc - hoy).days

        if dias_restantes < 0:
            resultado[nombre_usuario]["vencidas"] += 1
        elif dias_restantes <= 30:
            resultado[nombre_usuario]["proximoVencer"] += 1
        else:
            resultado[nombre_usuario]["vigentes"] += 1

        resultado[nombre_usuario]["certificacionesTotal"] += 1

        resultado[nombre_usuario]["detalle"].append({
            "registroActivoId": registro.id,
            "catalogoNombre": catalogo_nombre,
            "fechaCertificacion": str(cert.fechaCertificacion),
            "fechaVencimiento": str(cert.fechaVencimiento),
            "diasRestantes": dias_restantes
        })

    return list(resultado.values())

# ============================================================
# HALLAZGOS FILTRADO
# ============================================================
def obtener_hallazgos(
    db: Session,
    estado: str = "activo",   # activo | cerrado | todos
    fechaInicio=None,
    fechaFin=None,
    usuarioId=None
):
    f_inicio = parse_date(fechaInicio)
    f_fin = parse_date(fechaFin)
    if f_fin:
        f_fin = f_fin + timedelta(days=1)

    q = (
        db.query(ActReporteHallazgoGestion)
        .join(ActReporte, ActReporteHallazgoGestion.reporteId == ActReporte.id)
        .filter(ActReporteHallazgoGestion.activo == 1)
    )

    # 🔹 Estado del hallazgo (core de negocio)
    if estado == "activo":
        q = q.filter(ActReporteHallazgoGestion.estadoActualId != 6)
    elif estado == "cerrado":
        q = q.filter(ActReporteHallazgoGestion.estadoActualId == 6)
    # estado = "todos" → no se filtra

    if f_inicio:
        q = q.filter(ActReporte.fechaInspeccion >= f_inicio)
    if f_fin:
        q = q.filter(ActReporte.fechaInspeccion < f_fin)
    if usuarioId:
        q = q.filter(ActReporte.usuarioId == usuarioId)

    resultado = []

    for h in q.all():
        r = h.reporte
        epp = h.registro_activo
        catalogo = epp.catalogo if epp else None

        resultado.append({
            "reporteId": r.id,
            "fechaInspeccion": r.fechaInspeccion,
            "inspector": f"{r.usuario.nombre} {r.usuario.apellidos}",
            "estadoHallazgo": h.estado_actual.nombre if h.estado_actual else None,
            "eppNombre": catalogo.nombreCatalogo if catalogo else None,
            "requiereReemplazo": h.requiereReemplazo,
            "fechaCierre": h.fechaCierre
        })

    return resultado

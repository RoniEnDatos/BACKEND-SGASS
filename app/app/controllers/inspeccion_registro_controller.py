# app/controllers/inspeccion_registro_controller.py

import os
import base64
from datetime import datetime
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.activosEpps.act_reporte_model import ActReporte
from app.models.activosEpps.act_reporte_detalle_model import ActReporteDetalle
from app.models.activosEpps.act_reporte_foto_model import ActReporteFoto
from app.models.activosEpps.act_asignacion_usuario_model import ActAsignacionUsuario
from app.models.activosEpps.act_aprobador_inspeccion_model import ActAprobadorInspeccion
from app.models.activosEpps.act_reporte_destinatario_model import ActReporteDestinatario

from app.models.rel_coordinador_operador_model import RelCoordinadorOperador

from app.schemas.inspeccion_registro_schema import RegistroInspeccionSchema


def registrar_inspeccion(payload: RegistroInspeccionSchema, db: Session, user):
    """
    Registra una inspección de EPPs y genera:
    - ActReporte (cabecera)
    - ActReporteDetalle (detalle por pregunta)
    - ActReporteFoto (evidencias)
    - ActReporteHallazgoGestion (si hay hallazgos)
    - ActReporteDestinatario (bandeja del aprobador operativo)

    Lógica de responsables:
    - Si el usuario tiene coordinador en rel_coordinador_operador → responsableInicial = coordinador
    - Si NO tiene coordinador → responsableInicial = aprobador operativo (act_aprobador_inspeccion)
    """

    # ============================================================
    # 1. VALIDAR ASIGNACIÓN DEL ACTIVO AL USUARIO
    # ============================================================
    asignado = db.query(ActAsignacionUsuario).filter(
        ActAsignacionUsuario.registroActivoId == payload.registroActivoId,
        ActAsignacionUsuario.usuarioId == user.id,
        ActAsignacionUsuario.activo == True
    ).first()

    if not asignado:
        raise HTTPException(
            status_code=403,
            detail="El EPP no está asignado al usuario."
        )

    # ============================================================
    # 2. BUSCAR APROBADOR FINAL (OBLIGATORIO)
    #    - Se usa SIEMPRE para la bandeja de aprobación
    #    - También se usa como responsable inicial si NO hay coordinador
    # ============================================================
    aprobador = db.query(ActAprobadorInspeccion).filter(
        ActAprobadorInspeccion.tipoInspeccionId == payload.tipoInspeccionId,
        ActAprobadorInspeccion.activo == True
    ).first()

    if not aprobador:
        raise HTTPException(
            status_code=400,
            detail="No hay aprobador operativo configurado para este tipo de inspección."
        )

    # ============================================================
    # 3. BUSCAR COORDINADOR DIRECTO DEL OPERADOR (SI EXISTE)
    #    - Solo aplica para operadores/inspectores que dependen
    #      de un coordinador en rel_coordinador_operador
    # ============================================================
    rel_coord = db.query(RelCoordinadorOperador).filter(
        RelCoordinadorOperador.operadorId == user.id,
        RelCoordinadorOperador.activo == True
    ).first()

    if rel_coord:
        # Caso normal: operador que depende de un coordinador
        responsable_inicial = rel_coord.coordinadorId
    else:
        # Caso especial: coordinadores, supervisores, jefe, gerencia, analista, etc.
        # → sus hallazgos van directo al aprobador operativo
        responsable_inicial = aprobador.aprobadorId

    # ============================================================
    # 4. CREAR REPORTE PRINCIPAL
    # ============================================================
    ESTADO_PENDIENTE = 1
    ESTADO_HALLAZGO = 2

    reporte = ActReporte(
        tipoInspeccionId=payload.tipoInspeccionId,
        usuarioId=user.id,
        reporteEstadoId=ESTADO_PENDIENTE,
        fechaInspeccion=datetime.now(),
        latitud=payload.latitud,
        longitud=payload.longitud,
        observacionGeneral=payload.observacionGeneral,
        aceptacionPoliticaHSE=payload.aceptacionPoliticaHSE,
    )

    db.add(reporte)
    db.flush()   # para obtener reporte.id

    # ============================================================
    # 5. CREAR DETALLES + DETECTAR HALLAZGOS POR EPP
    # ============================================================
    from app.models.activosEpps.act_reporte_hallazgo_gestion_model import (
        ActReporteHallazgoGestion
    )

    epps_con_hallazgos = set()

    for r in payload.respuestas:
        detalle = ActReporteDetalle(
            reporteId=reporte.id,
            # Si viene registroActivoId en la respuesta, se usa ese;
            # si no, usamos el registroActivoId general del payload
            registroActivoId=r.registroActivoId or payload.registroActivoId,
            preguntaId=r.preguntaId,
            preguntaTexto=r.preguntaTexto,
            respuesta=r.respuesta,
            diasVencimiento=r.diasVencimiento
        )
        db.add(detalle)
        db.flush()

        # Si la respuesta es FALSE, se marca hallazgo en ese EPP
        if r.respuesta is False:
            epps_con_hallazgos.add(detalle.registroActivoId)

    # ============================================================
    # 6. CREAR REGISTROS DE HALLAZGO (UNO POR EPP CON FALLA)
    #    - El responsableInicial puede ser:
    #       a) Un coordinador (rel_coordinador_operador)
    #       b) El aprobador operativo (si no hay coordinador)
    # ============================================================
    if len(epps_con_hallazgos) > 0:
        for registroActivoId in epps_con_hallazgos:
            hallazgo = ActReporteHallazgoGestion(
                reporteId=reporte.id,
                registroActivoId=registroActivoId,
                estadoActualId=1,              # Etapa de coordinador / responsable inicial
                responsableId=responsable_inicial,
                activo=True
            )
            db.add(hallazgo)

        # Si hay al menos un EPP observado, el reporte pasa a estado Hallazgo
        reporte.reporteEstadoId = ESTADO_HALLAZGO
    else:
        # Si todo salió OK, se mantiene como Pendiente
        reporte.reporteEstadoId = ESTADO_PENDIENTE
    # ============================================================
    # 6.1 — DESACTIVAR ASIGNACIÓN DE LOS EPP CON HALLAZGO
    # ============================================================
    if epps_con_hallazgos:
        (
            db.query(ActAsignacionUsuario)
            .filter(
                ActAsignacionUsuario.usuarioId == user.id,
                ActAsignacionUsuario.registroActivoId.in_(list(epps_con_hallazgos)),
                ActAsignacionUsuario.activo == True,
                ActAsignacionUsuario.fechaDevolucion.is_(None)
            )
            .update(
                { ActAsignacionUsuario.activo: False },
                synchronize_session=False
            )
        )

    # ============================================================
    # 7. GUARDAR FOTOS DE LA INSPECCIÓN
    # ============================================================
    if payload.fotos:
        folder = os.path.join("app", "uploads", "fotos")
        os.makedirs(folder, exist_ok=True)

        index = 1
        for foto in payload.fotos:
            fecha_str = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"REP{reporte.id}_IMG{index}_{fecha_str}.jpg"
            path = os.path.join(folder, filename)

            with open(path, "wb") as f:
                f.write(base64.b64decode(foto.fotoBase64))

            nueva_foto = ActReporteFoto(
                reporteId=reporte.id,
                registroActivoId=foto.registroActivoId or payload.registroActivoId,
                fotoRuta=filename
            )
            db.add(nueva_foto)
            index += 1

    # ============================================================
    # 8. REGISTRO EN BANDEJA DEL APROBADOR OPERATIVO
    #    - Esto NO cambia: siempre va a ActReporteDestinatario con
    #      usuarioDestinoId = aprobador.aprobadorId
    # ============================================================
    destinatario = ActReporteDestinatario(
        reporteId=reporte.id,
        usuarioDestinoId=aprobador.aprobadorId,
        fechaEnvio=datetime.now().date(),
        activo=True
    )
    db.add(destinatario)

    # ============================================================
    # 9. CONFIRMAR TRANSACCIÓN
    # ============================================================
    db.commit()
    db.refresh(reporte)

    return {
        "message": "Inspección registrada correctamente",
        "reporteId": reporte.id,
        "responsableInicial": responsable_inicial,
        "estadoReporte": reporte.reporteEstadoId,
        "eppsConHallazgos": list(epps_con_hallazgos)
    }

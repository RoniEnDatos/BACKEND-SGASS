# ============================================================
# CONTROLADOR DE GESTIÓN DE HALLAZGOS — VERSIÓN FINAL COMPLETA
# ============================================================

from datetime import datetime
from fastapi import HTTPException
from sqlalchemy.orm import Session
import base64
import os

from app.models.activosEpps.act_reporte_hallazgo_gestion_model import ActReporteHallazgoGestion
from app.models.activosEpps.act_registro_activo_empresa_model import ActRegistroActivoEmpresa
from app.models.activosEpps.act_asignacion_usuario_model import ActAsignacionUsuario
from app.models.activosEpps.act_reporte_model import ActReporte
from app.models.activosEpps.act_aprobador_inspeccion_model import ActAprobadorInspeccion

from app.schemas.hallazgo_schema import MarcarReemplazoSchema, ConfirmarReemplazoSchema



# ============================================================
# 1) COORDINADOR REGISTRA SI REQUIERE O NO REEMPLAZO
# ============================================================
def marcar_reemplazo_coordinador(hallazgo_id: int, payload: MarcarReemplazoSchema, user, db: Session):

    # ------------------------------
    # VALIDAR HALLAZGO Y PERMISOS
    # ------------------------------
    hallazgo = db.query(ActReporteHallazgoGestion).filter_by(id=hallazgo_id).first()
    if not hallazgo:
        raise HTTPException(404, "Hallazgo no encontrado.")

    if hallazgo.estadoActualId != 1:
        raise HTTPException(403, "El hallazgo ya no se encuentra en etapa del coordinador.")

    if hallazgo.responsableId != user.id:
        raise HTTPException(403, "No eres el responsable asignado del hallazgo.")

    # Obtener reporte y EPP
    reporte = db.query(ActReporte).filter_by(id=hallazgo.reporteId).first()
    registro_actual = db.query(ActRegistroActivoEmpresa).filter_by(id=hallazgo.registroActivoId).first()

    # ============================================================
    # CASO 1 — NO REQUIERE REEMPLAZO
    # ============================================================
    if not payload.requiereReemplazo:

        # Buscar aprobador operativo
        aprobador = (
            db.query(ActAprobadorInspeccion)
            .filter_by(tipoInspeccionId=reporte.tipoInspeccionId, activo=True)
            .first()
        )

        if not aprobador:
            raise HTTPException(400, "No se encontró aprobador operativo configurado.")

        # Guardar comentario del coordinador
        hallazgo.descripcionNoRequiereReemplazo = payload.descripcionNoRequiereReemplazo

        # Actualizar estado del hallazgo
        hallazgo.requiereReemplazo = False
        hallazgo.numeroReserva = None
        hallazgo.reemplazoAsignacionId = None
        hallazgo.evidenciaFotoUrl = None
        hallazgo.evidenciaSubidaPorId = None

        hallazgo.estadoActualId = 5           # pasa directo al coordinador operativo
        hallazgo.responsableId = aprobador.aprobadorId

        # EPP se mantiene activo
        registro_actual.activo = True

        # REACTIVAR LA ASIGNACIÓN DEL EPP AL USUARIO
        asignacion = (
            db.query(ActAsignacionUsuario)
            .filter(
                ActAsignacionUsuario.registroActivoId == registro_actual.id,
                ActAsignacionUsuario.usuarioId == reporte.usuarioId,
                ActAsignacionUsuario.fechaDevolucion.is_(None)
            )
            .order_by(ActAsignacionUsuario.id.desc())
            .first()
        )

        if asignacion:
            asignacion.activo = True
            db.add(asignacion)


        # Reporte vuelve a Pendiente
        reporte.reporteEstadoId = 1

        db.commit()
        return {
            "message": "Hallazgo marcado como NO requiere reemplazo.",
            "requiereReemplazo": False
        }

    # ============================================================
    # CASO 2 — SÍ REQUIERE REEMPLAZO
    # ============================================================

    # Desactivar asignación antigua
    asignacion_antigua = (
        db.query(ActAsignacionUsuario)
        .filter(
            ActAsignacionUsuario.registroActivoId == registro_actual.id,
            ActAsignacionUsuario.usuarioId == reporte.usuarioId,
            ActAsignacionUsuario.fechaDevolucion.is_(None)
        )
        .first()
    )

    if asignacion_antigua:
        asignacion_antigua.fechaDevolucion = datetime.now()
        asignacion_antigua.activo = False
        db.add(asignacion_antigua)

    # Crear nuevo activo EPP
    nuevo_registro = ActRegistroActivoEmpresa(
        catalogoActivoId=registro_actual.catalogoActivoId,
        empresaId=registro_actual.empresaId,
        serieFabricante=payload.serieFabricante,
        codigoEmpresa=payload.codigoEmpresa,
        descripcion="Reemplazo generado por hallazgo",
        activo=True
    )
    db.add(nuevo_registro)
    db.flush()

    # Crear nueva asignación (NO activa aún)
    nueva_asignacion = ActAsignacionUsuario(
        registroActivoId=nuevo_registro.id,
        usuarioId=reporte.usuarioId,
        usuarioAsignaId=user.id,
        tipoAsignacionId=3,
        fechaAsignacion=None,
        fechaDevolucion=None,
        descripcion=payload.descripcion,
        activo=False
    )
    db.add(nueva_asignacion)
    db.flush()

    # Actualizar hallazgo
    hallazgo.requiereReemplazo = True
    hallazgo.numeroReserva = payload.numeroReserva
    hallazgo.reemplazoAsignacionId = nueva_asignacion.id
    hallazgo.estadoActualId = 3              # pasa al autor para subir evidencia
    hallazgo.responsableId = reporte.usuarioId

    db.commit()

    return {
        "message": "Reemplazo registrado correctamente. Pendiente confirmación del autor.",
        "requiereReemplazo": True,
        "nuevoRegistroId": nuevo_registro.id,
        "nuevaAsignacionId": nueva_asignacion.id
    }



# ============================================================
# 2) AUTOR CONFIRMA REEMPLAZO (solo si requiereReemplazo = True)
# ============================================================
def confirmar_reemplazo_autor(hallazgo_id: int, payload: ConfirmarReemplazoSchema, user, db: Session):

    hallazgo = db.query(ActReporteHallazgoGestion).filter_by(id=hallazgo_id).first()
    if not hallazgo:
        raise HTTPException(404, "Hallazgo no encontrado.")

    if hallazgo.estadoActualId != 3:
        raise HTTPException(403, "Este hallazgo no está asignado al autor.")

    if hallazgo.responsableId != user.id:
        raise HTTPException(403, "No eres el responsable asignado del hallazgo.")

    # Obtener asignación nueva
    asignacion_nueva = db.query(ActAsignacionUsuario).filter_by(
        id=hallazgo.reemplazoAsignacionId
    ).first()

    if not asignacion_nueva:
        raise HTTPException(400, "No existe la asignación del nuevo EPP.")

    # Guardar evidencia
    folder = os.path.join("app", "uploads", "hallazgos")
    os.makedirs(folder, exist_ok=True)

    filename = f"HZG_{hallazgo_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    filepath = os.path.join(folder, filename)

    with open(filepath, "wb") as f:
        f.write(base64.b64decode(payload.fotoBase64))

    hallazgo.evidenciaFotoUrl = f"/uploads/hallazgos/{filename}"
    hallazgo.evidenciaSubidaPorId = user.id

    # OJO → NO PONER fechaCierre AQUÍ
    # hallazgo.fechaCierre se coloca en APROBACIÓN FINAL

    # Activar nueva asignación
    asignacion_nueva.fechaAsignacion = datetime.now()
    asignacion_nueva.activo = True

    # Reporte vuelve a pendiente
    reporte = db.query(ActReporte).filter_by(id=hallazgo.reporteId).first()

    aprobador = (
        db.query(ActAprobadorInspeccion)
        .filter_by(tipoInspeccionId=reporte.tipoInspeccionId, activo=True)
        .first()
    )

    if not aprobador:
        raise HTTPException(400, "No se encontró aprobador operativo configurado.")

    hallazgo.estadoActualId = 5             # coordinador operativo
    hallazgo.responsableId = aprobador.aprobadorId

    reporte.reporteEstadoId = 1             # vuelve a Pendiente

    db.commit()

    return {"message": "Reemplazo confirmado. Pendiente aprobación del coordinador operativo."}

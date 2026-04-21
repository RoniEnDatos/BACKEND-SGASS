# app/services/inspeccion_visibilidad_service.py

from sqlalchemy.orm import Session
from app.models.usuario_model import ComUsuario
from app.models.activosEpps.act_reporte_model import ActReporte
from app.models.rel_supervisor_coordinador_model import RelSupervisorCoordinador
from app.models.rel_coordinador_operador_model import RelCoordinadorOperador

# Cargos con acceso total (solo visualización)
CARGOS_ACCESO_TOTAL = [9, 10, 11]  # Jefe OP.COM, SubGerente, Gerente

# Coordinador Operativo (ACCESO + APROBACIÓN)
CARGO_COORDINADOR_OPERATIVO = 5

# Coordinadores que gestionan operadores
CARGOS_COORDINADOR = [4, 6]  # Coordinador CM, Coordinador CP

# Supervisores que gestionan coordinadores
CARGOS_SUPERVISOR = [7, 8]   # Supervisor CM, Supervisor CP


def obtener_reportes_visibles(db: Session, usuario: ComUsuario):
    """
    Retorna una LISTA DE IDS de reportes que el usuario puede ver,
    según su rol y relaciones jerárquicas.
    """

    # ======================================================
    # 1. Coordinador operativo → ve TODO
    # ======================================================
    if usuario.cargoId == CARGO_COORDINADOR_OPERATIVO:
        ids = (
            db.query(ActReporte.id)
            .filter(ActReporte.activo == True)
            .all()
        )
        return [r[0] for r in ids]

    # ======================================================
    # 2. Cargos con acceso total → ven TODO
    # ======================================================
    if usuario.cargoId in CARGOS_ACCESO_TOTAL:
        ids = (
            db.query(ActReporte.id)
            .filter(ActReporte.activo == True)
            .all()
        )
        return [r[0] for r in ids]

    # ======================================================
    # 3. SUPERVISORES → ven reportes de los operadores
    #    de sus coordinadores asignados
    # ======================================================
    if usuario.cargoId in CARGOS_SUPERVISOR:
        # coordinadores asignados a este supervisor
        coordinadores = (
            db.query(RelSupervisorCoordinador.coordinadorId)
            .filter_by(supervisorId=usuario.id, activo=True)
            .all()
        )
        coordinadores_ids = [c[0] for c in coordinadores]

        if not coordinadores_ids:
            return []

        # operadores que dependen de esos coordinadores
        operadores = (
            db.query(RelCoordinadorOperador.operadorId)
            .filter(RelCoordinadorOperador.coordinadorId.in_(coordinadores_ids))
            .filter(RelCoordinadorOperador.activo == True)
            .all()
        )
        operadores_ids = [o[0] for o in operadores]

        if not operadores_ids:
            return []

        ids = (
            db.query(ActReporte.id)
            .filter(ActReporte.usuarioId.in_(operadores_ids))
            .filter(ActReporte.activo == True)
            .all()
        )
        return [r[0] for r in ids]

    # ======================================================
    # 4. COORDINADORES → ven reportes de sus operadores
    #    (y opcionalmente sus propios reportes)
    # ======================================================
    if usuario.cargoId in CARGOS_COORDINADOR:
        operadores = (
            db.query(RelCoordinadorOperador.operadorId)
            .filter_by(coordinadorId=usuario.id, activo=True)
            .all()
        )
        operadores_ids = [o[0] for o in operadores]

        # incluimos también sus propios reportes
        ids_query = db.query(ActReporte.id).filter(ActReporte.activo == True)

        if operadores_ids:
            ids_query = ids_query.filter(
                ActReporte.usuarioId.in_(operadores_ids + [usuario.id])
            )
        else:
            ids_query = ids_query.filter(ActReporte.usuarioId == usuario.id)

        ids = ids_query.all()
        return [r[0] for r in ids]

    # ======================================================
    # 5. OPERADOR → ve solo sus reportes
    # ======================================================
    ids = (
        db.query(ActReporte.id)
        .filter_by(usuarioId=usuario.id, activo=True)
        .all()
    )
    return [r[0] for r in ids]

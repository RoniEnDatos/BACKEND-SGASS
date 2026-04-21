from sqlalchemy.orm import Session
from app.models.usuario_model import ComUsuario
from app.models.rel_supervisor_coordinador_model import RelSupervisorCoordinador
from app.models.rel_coordinador_operador_model import RelCoordinadorOperador

# ==============================
# CONSTANTES DE CARGO
# ==============================
CARGOS_ACCESO_TOTAL = [9, 10, 11]   # Jefe OP.COM, SubGerente, Gerente
CARGO_COORDINADOR_OPERATIVO = 5
CARGOS_COORDINADOR = [4, 6]
CARGOS_SUPERVISOR = [7, 8]


def obtener_usuarios_visibles(db: Session, usuario: ComUsuario):
    """
    Retorna una LISTA DE IDs de usuarios que el usuario autenticado
    puede VISUALIZAR, según jerarquía organizacional.
    """

    # ======================================================
    # 1. Coordinador Operativo y Alta Gerencia → ven TODOS
    # ======================================================
    if usuario.cargoId == CARGO_COORDINADOR_OPERATIVO or usuario.cargoId in CARGOS_ACCESO_TOTAL:
        ids = db.query(ComUsuario.id).filter(ComUsuario.activo == True).all()
        return [u[0] for u in ids]

    # ======================================================
    # 2. SUPERVISORES → ven coordinadores + operadores
    # ======================================================
    if usuario.cargoId in CARGOS_SUPERVISOR:
        coordinadores = (
            db.query(RelSupervisorCoordinador.coordinadorId)
            .filter_by(supervisorId=usuario.id, activo=True)
            .all()
        )
        coord_ids = [c[0] for c in coordinadores]

        if not coord_ids:
            return [usuario.id]

        operadores = (
            db.query(RelCoordinadorOperador.operadorId)
            .filter(RelCoordinadorOperador.coordinadorId.in_(coord_ids))
            .filter(RelCoordinadorOperador.activo == True)
            .all()
        )
        op_ids = [o[0] for o in operadores]

        return list(set(coord_ids + op_ids + [usuario.id]))

    # ======================================================
    # 3. COORDINADORES → ven sus operadores
    # ======================================================
    if usuario.cargoId in CARGOS_COORDINADOR:
        operadores = (
            db.query(RelCoordinadorOperador.operadorId)
            .filter_by(coordinadorId=usuario.id, activo=True)
            .all()
        )
        op_ids = [o[0] for o in operadores]

        return list(set(op_ids + [usuario.id]))

    # ======================================================
    # 4. OPERADOR → solo se ve a sí mismo
    # ======================================================
    return [usuario.id]

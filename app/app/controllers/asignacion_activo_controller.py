from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from app.models.activosEpps.act_asignacion_usuario_model import ActAsignacionUsuario
from app.models.activosEpps.act_registro_activo_empresa_model import ActRegistroActivoEmpresa
from app.models.activosEpps.act_catalogo_activo_model import ActCatalogoActivo
from app.models.usuario_model import ComUsuario

from app.services.usuario_visibilidad_service import obtener_usuarios_visibles


# =========================================================
# 1. ASIGNACIONES DEL USUARIO AUTENTICADO
# =========================================================
def obtener_asignaciones_usuario_actual(db: Session, usuario_id: int):
    """
    Caso de uso:
    - Devuelve los activos asignados al usuario autenticado.
    """

    asignaciones = (
        db.query(ActAsignacionUsuario)
        .filter(
            ActAsignacionUsuario.usuarioId == usuario_id,
            ActAsignacionUsuario.activo == True
        )
        .options(
            joinedload(ActAsignacionUsuario.registro_activo)
                .joinedload(ActRegistroActivoEmpresa.catalogo)
                .joinedload(ActCatalogoActivo.tipo_activo),
            joinedload(ActAsignacionUsuario.registro_activo)
                .joinedload(ActRegistroActivoEmpresa.empresa)
        )
        .all()
    )

    return _mapear_asignaciones(asignaciones)


# =========================================================
# 2. ASIGNACIONES DE OTRO USUARIO (CON VISIBILIDAD)
# =========================================================
def obtener_asignaciones_por_usuario(
    db: Session,
    usuario_id: int,
    usuario_actual: ComUsuario
):
    """
    Devuelve:
    - Datos del usuario consultado
    - Activos asignados
    Aplica control de visibilidad jerárquico
    """

    # -----------------------------------------------------
    # 1. Validar visibilidad
    # -----------------------------------------------------
    ids_visibles = obtener_usuarios_visibles(db, usuario_actual)

    if usuario_id not in ids_visibles:
        raise HTTPException(
            status_code=403,
            detail="No tiene permisos para ver los activos de este usuario"
        )

    # -----------------------------------------------------
    # 2. Obtener usuario
    # -----------------------------------------------------
    usuario = (
        db.query(ComUsuario)
        .options(
            joinedload(ComUsuario.empresa),
            joinedload(ComUsuario.cargo)
        )
        .filter(ComUsuario.id == usuario_id)
        .first()
    )

    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    # -----------------------------------------------------
    # 3. Obtener asignaciones
    # -----------------------------------------------------
    asignaciones = (
        db.query(ActAsignacionUsuario)
        .filter(
            ActAsignacionUsuario.usuarioId == usuario_id,
            ActAsignacionUsuario.activo == True
        )
        .options(
            joinedload(ActAsignacionUsuario.registro_activo)
                .joinedload(ActRegistroActivoEmpresa.catalogo)
                .joinedload(ActCatalogoActivo.tipo_activo),
            joinedload(ActAsignacionUsuario.registro_activo)
                .joinedload(ActRegistroActivoEmpresa.empresa)
        )
        .all()
    )

    # -----------------------------------------------------
    # 4. Respuesta estructurada
    # -----------------------------------------------------
    return {
        "usuario": {
            "id": usuario.id,
            "nombre": usuario.nombre,
            "apellidos": usuario.apellidos,
            "usuario": usuario.usuario,
            "cargoId": usuario.cargoId,
            "cargoNombre": usuario.cargo.nombre if usuario.cargo else None,
            "empresaId": usuario.empresaId,
            "empresaNombre": usuario.empresa.empresa if usuario.empresa else None,
        },
        "asignaciones": _mapear_asignaciones(asignaciones)
    }


# =========================================================
# FUNCIÓN PRIVADA DE MAPEADO (REUTILIZABLE)
# =========================================================
def _mapear_asignaciones(asignaciones):
    """
    Transforma entidades ORM ActAsignacionUsuario
    en una estructura plana de salida para la API.
    """

    resultado = []

    for a in asignaciones:
        ra = a.registro_activo
        catalogo = ra.catalogo
        tipo = catalogo.tipo_activo
        empresa = ra.empresa

        resultado.append({
            "id": a.id,
            "fechaAsignacion": a.fechaAsignacion,

            "registroActivoId": ra.id,
            "codigoEmpresa": ra.codigoEmpresa,
            "serieFabricante": ra.serieFabricante,

            "catalogoId": catalogo.id,
            "catalogoNombre": catalogo.nombreCatalogo,

            "tipoActivoId": tipo.id,
            "tipoActivoNombre": tipo.nombre,

            "empresaId": empresa.id,
            "empresaNombre": empresa.empresa
        })

    return resultado

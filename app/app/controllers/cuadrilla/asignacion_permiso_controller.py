from sqlalchemy.orm import Session

from app.models.cuadrillas import CuadrillaAsignacionPermiso, CuadrillaTipoPermiso


def list_permisos_habilitados_por_cuadrilla(db: Session, cuadrilla_id: int):
    """
    Lista los tipos de permiso habilitados para una cuadrilla.

    Fuente de verdad:
    - cuadrilla_asignacion_permiso: define qué tipos de permiso están habilitados por cuadrilla.

    Reglas:
    - La asignación debe estar activa.
    - El tipo de permiso debe estar activo.

    Retorno:
    - Lista de registros con (id, nombre, cantFoto) del tipo de permiso.
    """

    return (
        db.query(
            CuadrillaTipoPermiso.id.label("id"),
            CuadrillaTipoPermiso.nombre.label("nombre"),
            CuadrillaTipoPermiso.cantFoto.label("cantFoto"),
        )
        .join(
            CuadrillaAsignacionPermiso,
            CuadrillaAsignacionPermiso.tipoPermisoId == CuadrillaTipoPermiso.id,
        )
        .filter(CuadrillaAsignacionPermiso.cuadrillaId == cuadrilla_id)
        .filter(CuadrillaAsignacionPermiso.activo == True)
        .filter(CuadrillaTipoPermiso.activo == True)
        .order_by(CuadrillaTipoPermiso.id.asc())
        .all()
    )

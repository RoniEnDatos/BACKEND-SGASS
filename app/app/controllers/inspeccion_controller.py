from sqlalchemy.orm import Session, joinedload

# Modelos usados
from app.models.activosEpps.act_usuario_tipo_inspeccion_model import ActUsuarioTipoInspeccion
from app.models.activosEpps.act_tipo_inspeccion_model import ActTipoInspeccion
from app.models.activosEpps.act_catalogo_inspeccion_model import ActCatalogoInspeccion
from app.models.activosEpps.act_catalogo_activo_model import ActCatalogoActivo
from app.models.activosEpps.act_catalogo_activo_preguntas_model import ActCatalogoActivoPregunta
from app.models.activosEpps.act_registro_activo_empresa_model import ActRegistroActivoEmpresa
from app.models.activosEpps.act_asignacion_usuario_model import ActAsignacionUsuario

from datetime import date


# ================================================================
# 1) Obtener tipos de inspección asignados al usuario
# ================================================================
def obtener_tipos_inspeccion_usuario(db: Session, usuario_id: int):

    registros = (
        db.query(ActUsuarioTipoInspeccion)
        .filter(
            ActUsuarioTipoInspeccion.usuarioId == usuario_id,
            ActUsuarioTipoInspeccion.activo == True
        )
        .options(joinedload(ActUsuarioTipoInspeccion.tipo_inspeccion))
        .all()
    )

    resultado = []
    for item in registros:
        resultado.append({
            "id": item.tipo_inspeccion.id,
            "nombre": item.tipo_inspeccion.nombre,
            "descripcion": item.tipo_inspeccion.descripcion
        })

    return resultado


# ================================================================
# 2) Obtener catálogos + preguntas + activos asignados del usuario
# ================================================================
def obtener_catalogos_y_activos_por_tipo(db: Session, usuario_id: int, tipo_inspeccion_id: int):

    hoy = date.today()

    asignaciones = (
        db.query(ActAsignacionUsuario)
        .filter(
            ActAsignacionUsuario.usuarioId == usuario_id,
            ActAsignacionUsuario.activo == True
        )
        .options(
            joinedload(ActAsignacionUsuario.registro_activo)
                .joinedload(ActRegistroActivoEmpresa.catalogo)
                .joinedload(ActCatalogoActivo.preguntas)
                .joinedload(ActCatalogoActivoPregunta.tipo_input),

            joinedload(ActAsignacionUsuario.registro_activo)
                .joinedload(ActRegistroActivoEmpresa.certificaciones)
        )
        .all()
    )

    resultado = []

    for asignacion in asignaciones:

        reg = asignacion.registro_activo   # EPP físico
        cat = reg.catalogo                 # Catálogo del EPP

        # Verificamos si corresponde al proceso solicitado
        relacion_proceso = (
            db.query(ActCatalogoInspeccion)
            .filter(
                ActCatalogoInspeccion.catalogoActivoId == cat.id,
                ActCatalogoInspeccion.tipoInspeccionId == tipo_inspeccion_id,
                ActCatalogoInspeccion.activo == True
            )
            .first()
        )

        if not relacion_proceso:
            continue

        # Preguntas
        preguntas_format = [
            {
                "id": p.id,
                "nombre": p.nombre,
                "tipoInputId": p.tipoInputId,
                "tipoInputNombre": p.tipo_input.nombre
            }
            for p in cat.preguntas
        ]

        # Certificación individual
        cert = None
        dias_restantes = None

        if reg.certificaciones:
            cert = sorted(
                reg.certificaciones,
                key=lambda c: c.fechaCertificacion,
                reverse=True
            )[0]

            dias_restantes = (cert.fechaVencimiento - hoy).days


        resultado.append({
            "catalogoId": cat.id,
            "catalogoNombre": cat.nombreCatalogo,
            "catalogoDescripcion": cat.descripcion,
            "requiereFoto": cat.requiereFoto,

            "preguntas": preguntas_format,

            #
            "datoActivoAsignado": {
                "registroActivoId": reg.id,
                "codigoEmpresa": reg.codigoEmpresa,
                "serieFabricante": reg.serieFabricante
            },

            # 
            "certificacion": {
                "fechaCertificacion": cert.fechaCertificacion if cert else None,
                "fechaVencimiento": cert.fechaVencimiento if cert else None,
                "diasRestantes": dias_restantes
            } if cert else None
        })

    return resultado

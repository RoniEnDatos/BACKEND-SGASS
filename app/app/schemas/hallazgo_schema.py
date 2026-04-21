# app/schemas/hallazgo_schema.py
# ============================================================
# ESQUEMAS Pydantic PARA GESTIÓN DE HALLAZGOS
# ============================================================

from pydantic import BaseModel


# ============================================================
# COORDINADOR → marcar gestión del hallazgo
#
# - requiereReemplazo:
#       True  → se crea nuevo EPP y nueva asignación (activo=0)
#       False → solo gestión, pasa al coordinador operativo
#
# - numeroReserva:
#       Obligatorio si requiereReemplazo es True
#
# - serieFabricante / codigoEmpresa:
#       Datos del nuevo EPP que se creará en act_registroActivo_empresa
#
# - descripcion:
#       Comentario opcional del coordinador (por ahora solo se envía,
#       puedes luego mapearlo a algún campo en la tabla si lo necesitas)
# ============================================================
class MarcarReemplazoSchema(BaseModel):
    requiereReemplazo: bool
    descripcionNoRequiereReemplazo: str | None = None
    numeroReserva: str | None = None
    serieFabricante: str | None = None
    codigoEmpresa: str | None = None
    descripcion: str | None = None


# ============================================================
# AUTOR → confirmar reemplazo
#
# - fotoBase64:
#       Imagen en base64 (sin prefijo data:image/...)
#
# - comentario:
#       Comentario opcional del autor (no se persiste aún, pero queda
#       disponible si luego se desea guardar en BD)
# ============================================================
class ConfirmarReemplazoSchema(BaseModel):
    fotoBase64: str
    comentario: str | None = None

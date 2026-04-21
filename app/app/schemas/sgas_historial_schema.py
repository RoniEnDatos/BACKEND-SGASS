from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


# ==========================================================
# SCHEMA DE LISTADO DE REPORTES
# ==========================================================
class SgasReporteHistorialOutSchema(BaseModel):
    id: int
    usuarioId: int
    usuarioNombre: Optional[str] = None
    procesoId: int
    procesoNombre: Optional[str] = None
    subAreaId: int
    subAreaNombre: Optional[str] = None
    latitud: Optional[float] = None
    longitud: Optional[float] = None
    fechaRegistro: datetime
    activo: bool
    totalRespuestas: int
    totalFotos: int


# ==========================================================
# SCHEMA DE DETALLE DE RESPUESTA
# ==========================================================
class SgasReporteDetalleItemSchema(BaseModel):
    id: int
    reporteId: int
    preguntaId: int
    pregunta: Optional[str] = None
    respuesta: Optional[str] = None


# ==========================================================
# SCHEMA DE DETALLE DE FOTO
# ==========================================================
class SgasReporteFotoItemSchema(BaseModel):
    id: int
    reporteId: int
    preguntaId: int
    pregunta: Optional[str] = None
    foto: str


# ==========================================================
# SCHEMA DE DETALLE COMPLETO DEL REPORTE
# ==========================================================
class SgasReporteDetalleOutSchema(BaseModel):
    id: int
    usuarioId: int
    usuarioNombre: Optional[str] = None
    procesoId: int
    procesoNombre: Optional[str] = None
    subAreaId: int
    subAreaNombre: Optional[str] = None
    latitud: Optional[float] = None
    longitud: Optional[float] = None
    fechaRegistro: datetime
    activo: bool
    detalles: List[SgasReporteDetalleItemSchema]
    fotos: List[SgasReporteFotoItemSchema]
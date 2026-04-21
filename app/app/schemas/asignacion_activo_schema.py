from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class UsuarioResumenSchema(BaseModel):
    id: int
    nombre: str
    apellidos: str
    usuario: str
    cargoId: Optional[int] = None
    cargoNombre: Optional[str] = None
    empresaId: Optional[int] = None
    empresaNombre: Optional[str] = None

    class Config:
        from_attributes = True


class AsignacionActivoOutSchema(BaseModel):
    id: int
    fechaAsignacion: Optional[datetime] = None

    registroActivoId: int
    codigoEmpresa: Optional[str] = None
    serieFabricante: Optional[str] = None

    catalogoId: int
    catalogoNombre: str

    tipoActivoId: int
    tipoActivoNombre: str

    empresaId: int
    empresaNombre: str

    class Config:
        from_attributes = True


class UsuarioAsignacionesOutSchema(BaseModel):
    usuario: UsuarioResumenSchema
    asignaciones: List[AsignacionActivoOutSchema]

    class Config:
        from_attributes = True

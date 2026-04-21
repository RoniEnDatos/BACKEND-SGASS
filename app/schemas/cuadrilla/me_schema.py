from pydantic import BaseModel
from typing import Optional


class CuadrillaMeOut(BaseModel):
    """
    Respuesta mínima para control de vistas en frontend.

    - tieneCuadrilla: indica si el usuario tiene una cuadrilla activa
    - cuadrillaId / cuadrillaNombre: contexto cuando aplica
    """
    tieneCuadrilla: bool
    cuadrillaId: Optional[int] = None
    cuadrillaNombre: Optional[str] = None

    class Config:
        orm_mode = True

class CuadrillaIntegranteOut(BaseModel):
    usuarioId: int
    nombre: str
    apellidos: str
    usuario: str

    class Config:
        orm_mode = True

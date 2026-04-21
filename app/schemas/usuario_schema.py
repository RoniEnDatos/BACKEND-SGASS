from pydantic import BaseModel, Field
from typing import Optional
# ==========================================
# SCHEMA PARA CREAR USUARIO
# ==========================================
class UsuarioCreateSchema(BaseModel):
    nombre: str = Field(..., min_length=2)
    apellidos: str = Field(..., min_length=2)
    usuario: str = Field(..., min_length=3)
    contrasenia: str = Field(..., min_length=4)

    empresaId: int
    cargoId: int


# ==========================================
# SCHEMA PARA RESPUESTA DE USUARIO
# ==========================================
class UsuarioOutSchema(BaseModel):
    id: int
    nombre: str
    apellidos: str
    usuario: str
    empresaId: int
    empresaNombre: Optional[str] = None

    cargoId: int
    cargoNombre: Optional[str] = None

class UsuarioEmpresaOutSchema(BaseModel):
    """
    DTO para listar usuarios activos de la empresa del usuario autenticado.
    Ideal para combos/selectores (asistencia, reemplazos).
    """
    id: int
    nombre: str
    apellidos: str
    usuario: str
    empresaId: int
    cargoId: int


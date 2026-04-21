from pydantic import BaseModel


class CuadrillaPermisoOut(BaseModel):
    """
    DTO de salida para permisos habilitados a una cuadrilla.

    Campos:
    - id: ID del tipo de permiso
    - nombre: nombre del tipo de permiso
    - cantFoto: cantidad de fotos requeridas para ese permiso
    """
    id: int
    nombre: str
    cantFoto: int

    class Config:
        orm_mode = True

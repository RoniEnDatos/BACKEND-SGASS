from pydantic import BaseModel
from typing import List


class FormularioTipoInputMiniSchema(BaseModel):
    id: int
    nombre: str
    tipoHTML: str
    descripcion: str | None = None

    class Config:
        from_attributes = True


class SgasHojaRutaOpcionMiniSchema(BaseModel):
    id: int
    opcion: str

    class Config:
        from_attributes = True


class SgasHojaRutaOutSchema(BaseModel):
    id: int
    procesoId: int
    pregunta: str
    cantidadFoto: int
    tipoInput: FormularioTipoInputMiniSchema
    opciones: List[SgasHojaRutaOpcionMiniSchema]

    class Config:
        from_attributes = True
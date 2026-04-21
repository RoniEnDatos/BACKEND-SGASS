# app/schemas/inspeccion_registro_schema.py

from pydantic import BaseModel
from typing import List, Optional


class DetalleInspeccionSchema(BaseModel):
    """
    Detalle individual de una inspección.
    Representa la respuesta a una pregunta.
    """
    preguntaId: int
    # Texto de la pregunta, para no depender de joins al consultar el detalle
    preguntaTexto: Optional[str] = None
    respuesta: bool
    diasVencimiento: Optional[int] = None

    # Aquí llega el registroActivoId correcto por cada EPP
    registroActivoId: Optional[int] = None


class FotoInspeccionSchema(BaseModel):
    """
    Foto asociada a la inspección.
    Puede haber 0, 1 o varias fotos.
    """
    registroActivoId: int
    fotoBase64: str  # Imagen en Base64 enviada desde el front


class RegistroInspeccionSchema(BaseModel):
    """
    Estructura completa para registrar una inspección.
    Se utiliza para crear:
    - act_reporte
    - act_reporte_detalle
    - act_reporte_foto
    """
    tipoInspeccionId: int
    registroActivoId: int  # registro principal (por si lo necesitas como fallback)

    observacionGeneral: Optional[str] = None
    latitud: Optional[str] = None
    longitud: Optional[str] = None
    aceptacionPoliticaHSE: Optional[str] = None   
    # Lista de respuestas (preguntas del catálogo)
    respuestas: List[DetalleInspeccionSchema]

    # Fotos opcionales
    fotos: Optional[List[FotoInspeccionSchema]] = None

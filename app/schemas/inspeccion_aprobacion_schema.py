# app/schemas/inspeccion_aprobacion_schema.py

from pydantic import BaseModel

class RechazoSchema(BaseModel):
    motivo: str

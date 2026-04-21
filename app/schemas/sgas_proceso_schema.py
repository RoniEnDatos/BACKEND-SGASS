from pydantic import BaseModel


class SgasProcesoOutSchema(BaseModel):
    id: int
    proceso: str

    class Config:
        from_attributes = True
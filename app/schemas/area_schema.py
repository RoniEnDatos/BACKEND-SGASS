from pydantic import BaseModel


class AreaOutSchema(BaseModel):
    id: int
    empresaId: int
    area: str

    class Config:
        from_attributes = True
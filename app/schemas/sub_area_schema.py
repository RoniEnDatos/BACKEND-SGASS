from pydantic import BaseModel


class SubAreaOutSchema(BaseModel):
    id: int
    areaId: int
    subArea: str

    class Config:
        from_attributes = True
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.config.database import Base


class ComSubArea(Base):
    __tablename__ = "com_sub_area"

    # ==========================================================
    # RESTRICCIÓN DE UNICIDAD
    # - No permitir duplicados de subárea dentro de la misma área
    # ==========================================================
    __table_args__ = (
        UniqueConstraint("areaId", "subArea", name="uq_area_subarea"),
    )

    # ==========================================================
    # CAMPOS
    # ==========================================================
    id = Column(
        Integer, 
        primary_key=True, 
        index=True
        )

    areaId = Column(
        Integer,
        ForeignKey("com_area.id"),
        nullable=False
        )

    subArea = Column(
        String(150), 
        nullable=False
        )

    activo = Column(
        Boolean, 
        default=True
        )

    # ==========================================================
    # RELACIONES
    # ==========================================================
    area = relationship("ComArea", back_populates="subareas")

    # ==========================================================
    # REPRESENTACIÓN
    # ==========================================================
    def __repr__(self):
        return f"<ComSubArea(id={self.id}, subArea={self.subArea}, areaId={self.areaId})>"
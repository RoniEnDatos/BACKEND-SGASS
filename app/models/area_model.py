from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base


class ComArea(Base):
    __tablename__ = "com_area"

    # ==========================================================
    # CAMPOS
    # ==========================================================
    id = Column(Integer, primary_key=True, index=True)

    empresaId = Column(
        Integer,
        ForeignKey("com_empresa.id"),
        nullable=False
    )

    area = Column(String(150), nullable=False)

    activo = Column(Boolean, default=True)

    # ==========================================================
    # RELACIONES
    # ==========================================================
    empresa = relationship("ComEmpresa", back_populates="areas")
    subareas = relationship("ComSubArea", back_populates="area")

    # ==========================================================
    # REPRESENTACIÓN
    # ==========================================================
    def __repr__(self):
        return f"<ComArea(id={self.id}, area={self.area}, empresaId={self.empresaId})>"
from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from app.config.database import Base


class SgasProceso(Base):
    __tablename__ = "sgas_proceso"

    # ==========================================================
    # CAMPOS
    # ==========================================================
    id = Column(Integer, primary_key=True, index=True)
    proceso = Column(String(150), nullable=False)
    activo = Column(Boolean, default=True)

    # ==========================================================
    # RELACIONES
    # ==========================================================
    hojas_ruta = relationship("SgasHojaRuta", back_populates="proceso")

    # ==========================================================
    # REPRESENTACIÓN
    # ==========================================================
    def __repr__(self):
        return f"<SgasProceso(id={self.id}, proceso={self.proceso})>"
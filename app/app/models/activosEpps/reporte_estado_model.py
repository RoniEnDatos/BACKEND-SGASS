from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from app.config.database import Base

class ReporteEstado(Base):
    """
    Estado general del reporte:
        1 = Pendiente
        2 = Hallazgo
        3 = Aprobado
        4 = Rechazado
    """
    __tablename__ = "reporte_estado"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(50), nullable=False, unique=True)
    activo = Column(Boolean, default=True)

    # Relación hacia los estados internos del hallazgo
    hallazgo_estados = relationship(
        "ReporteHallazgoEstado",
        back_populates="estado_general"
    )

    def __repr__(self):
        return f"<ReporteEstado(id={self.id}, nombre={self.nombre})>"

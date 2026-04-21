# app/models/activosEpps/reporte_hallazgo_estado_model.py

from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base

class ReporteHallazgoEstado(Base):
    """
    Estados internos del flujo de un hallazgo.
    Todos estos estados pertenecen al estado general "Hallazgo" (estadoId = 2).

    Ejemplos:
        - Pendiente Coordinador de Área
        - Pendiente Autor Inspección
        - Pendiente Coordinador Operativo
        - Cerrado
    """
    __tablename__ = "reporte_hallazgo_estado"

    id = Column(Integer, primary_key=True, index=True)

    # Apunta DIRECTO a reporte_estado.id (2 = Hallazgo)
    estadoId = Column(Integer, ForeignKey("reporte_estado.id"), nullable=False)

    nombre = Column(String(100), nullable=False, unique=True)
    activo = Column(Boolean, default=True)

    # Relación hacia reporte_estado
    estado_general = relationship(
        "ReporteEstado",
        back_populates="hallazgo_estados"
    )

    # Relación con act_reporte_hallazgo_gestion.estadoActualId
    gestiones = relationship(
        "ActReporteHallazgoGestion",
        back_populates="estado_actual"
    )

    def __repr__(self):
        return f"<HallazgoEstado(id={self.id}, nombre={self.nombre})>"

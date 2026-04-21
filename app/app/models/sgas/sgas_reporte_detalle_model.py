from sqlalchemy import Column, Integer, ForeignKey, Text
from sqlalchemy.orm import relationship

from app.config.database import Base


class SgasReporteDetalle(Base):
    __tablename__ = "sgas_reporte_detalle"

    # ==========================================================
    # CAMPOS
    # ==========================================================
    id = Column(Integer, primary_key=True, index=True)

    reporteId = Column(
        Integer,
        ForeignKey("sgas_reporte.id"),
        nullable=False
    )

    preguntaId = Column(
        Integer,
        ForeignKey("sgas_hoja_ruta.id"),
        nullable=False
    )

    respuesta = Column(Text, nullable=True)

    # ==========================================================
    # RELACIONES
    # ==========================================================
    reporte = relationship("SgasReporte", back_populates="detalles")
    pregunta = relationship("SgasHojaRuta")

    # ==========================================================
    # REPRESENTACIÓN
    # ==========================================================
    def __repr__(self):
        return (
            f"<SgasReporteDetalle(id={self.id}, reporteId={self.reporteId}, "
            f"preguntaId={self.preguntaId})>"
        )
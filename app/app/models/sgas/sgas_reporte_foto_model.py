from sqlalchemy import Column, Integer, ForeignKey, String
from sqlalchemy.orm import relationship

from app.config.database import Base


class SgasReporteFoto(Base):
    __tablename__ = "sgas_reporte_foto"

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

    foto = Column(String(255), nullable=False)

    # ==========================================================
    # RELACIONES
    # ==========================================================
    reporte = relationship("SgasReporte", back_populates="fotos")
    pregunta = relationship("SgasHojaRuta")

    # ==========================================================
    # REPRESENTACIÓN
    # ==========================================================
    def __repr__(self):
        return (
            f"<SgasReporteFoto(id={self.id}, reporteId={self.reporteId}, "
            f"preguntaId={self.preguntaId}, foto={self.foto})>"
        )
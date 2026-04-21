from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.config.database import Base

class ActReporte(Base):
    __tablename__ = "act_reporte"

    id = Column(Integer, primary_key=True, index=True)
    tipoInspeccionId = Column(Integer, ForeignKey("act_tipo_inspeccion.id"), nullable=False)
    usuarioId = Column(Integer, ForeignKey("com_usuario.id"), nullable=False)

    # Estado general del reporte: Pendiente / Hallazgo / Aprobado / Rechazado
    reporteEstadoId = Column(Integer, ForeignKey("reporte_estado.id"), nullable=False)

    fechaInspeccion = Column(DateTime, default=datetime.now, nullable=False)
    latitud = Column(String(50))
    longitud = Column(String(50))
    observacionGeneral = Column(Text)
    aceptacionPoliticaHSE = Column(Text, nullable=True)
    activo = Column(Boolean, default=True)

    # ==========================
    # Relaciones ORM
    # ==========================

    tipo_inspeccion = relationship("ActTipoInspeccion", back_populates="reportes")
    usuario = relationship("ComUsuario", back_populates="reportes")

    detalles = relationship("ActReporteDetalle", back_populates="reporte")

    fotos = relationship("ActReporteFoto", back_populates="reporte", cascade="all, delete-orphan")

    # Relación con hallazgos (si existen)
    hallazgos_gestion = relationship("ActReporteHallazgoGestion", back_populates="reporte")

    # Relación con la tabla de estados de reporte
    estado = relationship("ReporteEstado")

    destinatarios = relationship(
    "ActReporteDestinatario",
    back_populates="reporte",
    cascade="all, delete-orphan"
)


    def __repr__(self):
        return f"<ActReporte(id={self.id}, estado={self.reporteEstadoId})>"

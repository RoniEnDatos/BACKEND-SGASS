# app/models/activosEpps/act_reporte_destinatario_model.py

from datetime import datetime, date
from sqlalchemy import (
    Column,
    Integer,
    ForeignKey,
    Date,
    DateTime,
    Boolean,
    String
)
from sqlalchemy.orm import relationship

from app.config.database import Base


class ActReporteDestinatario(Base):
    __tablename__ = "act_reporte_destinatario"

    id = Column(Integer, primary_key=True, index=True)

    reporteId = Column(Integer, ForeignKey("act_reporte.id"), nullable=False)
    usuarioDestinoId = Column(Integer, ForeignKey("com_usuario.id"), nullable=False)

    # Ya NO hay estado aquí
    # Solo fechas y datos de log

    fechaEnvio = Column(Date, default=date.today, nullable=False)
    fechaLectura = Column(DateTime)
    fechaRevision = Column(DateTime)

    motivoRechazo = Column(String(255))
    activo = Column(Boolean, default=True)

    reporte = relationship("ActReporte", back_populates="destinatarios")
    usuario_destino = relationship("ComUsuario", back_populates="reportes_recibidos")

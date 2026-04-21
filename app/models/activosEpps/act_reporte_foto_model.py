from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base

class ActReporteFoto(Base):
    __tablename__ = "act_reporte_foto"

    id = Column(Integer, primary_key=True, index=True)
    reporteId = Column(Integer, ForeignKey("act_reporte.id"), nullable=False)
    registroActivoId = Column(Integer, ForeignKey("act_registro_activo_empresa.id"), nullable=False)

    fotoRuta = Column(String(255), nullable=False)

    reporte = relationship("ActReporte", back_populates="fotos")
    registro_activo = relationship("ActRegistroActivoEmpresa", back_populates="fotos")

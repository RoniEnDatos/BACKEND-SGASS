from sqlalchemy import Column, Integer, Boolean, String, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base

class ActReporteDetalle(Base):
    __tablename__ = "act_reporte_detalle"

    id = Column(Integer, primary_key=True, index=True)
    reporteId = Column(Integer, ForeignKey("act_reporte.id"), nullable=False)
    registroActivoId = Column(Integer, ForeignKey("act_registro_activo_empresa.id"), nullable=False)
    preguntaId = Column(Integer, ForeignKey("act_catalogo_activo_preguntas.id"), nullable=False)

    preguntaTexto = Column(String(255), nullable=False)
    respuesta = Column(Boolean, nullable=False)
    diasVencimiento = Column(Integer)

    reporte = relationship("ActReporte", back_populates="detalles")
    registro_activo = relationship("ActRegistroActivoEmpresa", back_populates="reportes_detalle")
    pregunta = relationship("ActCatalogoActivoPregunta", back_populates="reportes_detalle")

    

from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base

class ActCatalogoActivoPregunta(Base):
    __tablename__ = "act_catalogo_activo_preguntas"

    id = Column(Integer, primary_key=True, index=True)
    catalogoActivoId = Column(Integer, ForeignKey("act_catalogo_activo.id"), nullable=False)
    nombre = Column(String(255), nullable=False)
    tipoInputId = Column(Integer, ForeignKey("formulario_tipo_input.id"), nullable=False)
    activo = Column(Boolean, default=True)

    catalogo = relationship("ActCatalogoActivo", back_populates="preguntas")
    tipo_input = relationship("FormularioTipoInput")
    reportes_detalle = relationship("ActReporteDetalle", back_populates="pregunta")

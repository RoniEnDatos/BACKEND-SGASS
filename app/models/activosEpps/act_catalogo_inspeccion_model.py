from sqlalchemy import Column, Integer, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base

class ActCatalogoInspeccion(Base):
    __tablename__ = "act_catalogo_inspeccion"

    id = Column(Integer, primary_key=True, index=True)
    catalogoActivoId = Column(Integer, ForeignKey("act_catalogo_activo.id"), nullable=False)
    tipoInspeccionId = Column(Integer, ForeignKey("act_tipo_inspeccion.id"), nullable=False)
    activo = Column(Boolean, default=True)

    catalogo = relationship("ActCatalogoActivo", back_populates="inspecciones")
    tipo_inspeccion = relationship("ActTipoInspeccion", back_populates="catalogos")

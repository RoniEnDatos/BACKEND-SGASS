from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base

class ActCatalogoActivo(Base):
    __tablename__ = "act_catalogo_activo"

    id = Column(Integer, primary_key=True, index=True)

    tipoActivoId = Column(Integer, ForeignKey("act_tipo_activo.id"), nullable=False)
    nombreCatalogo = Column(String(150), nullable=False, unique=True)
    descripcion = Column(String(255))
    requiereFoto = Column(Boolean, default=False)
    activo = Column(Boolean, default=True)

    tipo_activo = relationship("ActTipoActivo", back_populates="catalogos")
    preguntas = relationship("ActCatalogoActivoPregunta", back_populates="catalogo")
    activos = relationship("ActRegistroActivoEmpresa", back_populates="catalogo")
    inspecciones = relationship("ActCatalogoInspeccion", back_populates="catalogo")

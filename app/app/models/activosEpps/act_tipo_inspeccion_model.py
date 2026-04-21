from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from app.config.database import Base

class ActTipoInspeccion(Base):
    __tablename__ = "act_tipo_inspeccion"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(150), nullable=False, unique=True)
    descripcion = Column(String(255))
    activo = Column(Boolean, default=True)

    reportes = relationship("ActReporte", back_populates="tipo_inspeccion")
    catalogos = relationship("ActCatalogoInspeccion", back_populates="tipo_inspeccion")
    aprobadores = relationship("ActAprobadorInspeccion", back_populates="tipo_inspeccion")
    usuarios_con_acceso = relationship("ActUsuarioTipoInspeccion", back_populates="tipo_inspeccion")

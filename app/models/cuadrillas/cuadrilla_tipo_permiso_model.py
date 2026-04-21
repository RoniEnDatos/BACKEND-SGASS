from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from app.config.database import Base

class CuadrillaTipoPermiso(Base):
    __tablename__ = "cuadrilla_tipo_permiso"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    cantFoto = Column(Integer, default=0)
    activo = Column(Boolean, default=True)

    asignaciones_cuadrillas = relationship("CuadrillaAsignacionPermiso", back_populates="tipo_permiso")


    def __repr__(self):
        return f"<CuadrillaTipoPermiso(nombre={self.nombre}, cantFoto={self.cantFoto})>"
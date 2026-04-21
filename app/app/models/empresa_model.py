from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from app.config.database import Base

class ComEmpresa(Base):
    __tablename__ = "com_empresa"

    id = Column(Integer, primary_key=True, index=True)
    empresa = Column(String(150), nullable=False)
    activo = Column(Boolean, default=True)

    usuarios = relationship("ComUsuario", back_populates="empresa")
    activos_empresa = relationship("ActRegistroActivoEmpresa", back_populates="empresa")
    cuadrillas = relationship("EmpresaCuadrilla", back_populates="empresa")
    areas = relationship("ComArea", back_populates="empresa")
    
    def __repr__(self):
        return f"<ComEmpresa(id={self.id}, empresa={self.empresa})>"

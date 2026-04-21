from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base

class EmpresaCuadrilla(Base):
    __tablename__ = "empresa_cuadrilla"

    id = Column(Integer, primary_key=True, index=True)
    empresaId = Column(Integer, ForeignKey("com_empresa.id"), nullable=False)
    nombre = Column(String(150), nullable=False)
    activo = Column(Boolean, default=True)

    # Relación con la empresa
    empresa = relationship("ComEmpresa", back_populates="cuadrillas")
    asignaciones_permisos = relationship("CuadrillaAsignacionPermiso", back_populates="cuadrilla")
    usuarios_asignados = relationship("CuadrillaUsuario", back_populates="cuadrilla")
    
    def __repr__(self):
        return f"<EmpresaCuadrilla(id={self.id}, nombre={self.nombre})>"
from sqlalchemy import Column, Integer, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base

class CuadrillaUsuario(Base):
    __tablename__ = "cuadrilla_usuario"

    id = Column(Integer, primary_key=True, index=True)
    cuadrillaId = Column(Integer, ForeignKey("empresa_cuadrilla.id"), nullable=False)
    usuarioId = Column(Integer, ForeignKey("com_usuario.id"), nullable=False)
    activo = Column(Boolean, default=True)

    # Relaciones
    cuadrilla = relationship("EmpresaCuadrilla", back_populates="usuarios_asignados")
    usuario = relationship("ComUsuario", back_populates="cuadrillas_asignadas")
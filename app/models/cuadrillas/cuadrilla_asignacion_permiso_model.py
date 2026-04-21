from sqlalchemy import Column, Integer, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base

class CuadrillaAsignacionPermiso(Base):
    __tablename__ = "cuadrilla_asignacion_permiso"

    id = Column(Integer, primary_key=True, index=True)
    # Relación con empresa_cuadrilla
    cuadrillaId = Column(Integer, ForeignKey("empresa_cuadrilla.id"), nullable=False)
    # Relación con cuadrilla_tipo_permiso
    tipoPermisoId = Column(Integer, ForeignKey("cuadrilla_tipo_permiso.id"), nullable=False)
    activo = Column(Boolean, default=True)

    # Relaciones para acceder fácilmente a los datos desde el código
    cuadrilla = relationship("EmpresaCuadrilla", back_populates="asignaciones_permisos")
    tipo_permiso = relationship("CuadrillaTipoPermiso", back_populates="asignaciones_cuadrillas")
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base

class ActRegistroActivoEmpresa(Base):
    __tablename__ = "act_registro_activo_empresa"

    id = Column(Integer, primary_key=True, index=True)
    catalogoActivoId = Column(Integer, ForeignKey("act_catalogo_activo.id"), nullable=False)
    empresaId = Column(Integer, ForeignKey("com_empresa.id"), nullable=False)

    serieFabricante = Column(String(100), unique=True)
    codigoEmpresa = Column(String(100), unique=True)
    descripcion = Column(String(255))
    activo = Column(Boolean, default=True)

    catalogo = relationship("ActCatalogoActivo", back_populates="activos")
    empresa = relationship("ComEmpresa", back_populates="activos_empresa")
    asignaciones = relationship("ActAsignacionUsuario", back_populates="registro_activo")
    certificaciones = relationship("ActCertificacionActivo", back_populates="registro_activo")
    fotos = relationship("ActReporteFoto", back_populates="registro_activo")
    reportes_detalle = relationship("ActReporteDetalle", back_populates="registro_activo")

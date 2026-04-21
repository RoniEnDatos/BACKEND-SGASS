from sqlalchemy import Column, Integer, String, Date, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base

class ActCertificacionActivo(Base):
    __tablename__ = "act_certificacion_activo"

    id = Column(Integer, primary_key=True, index=True)
    registroActivoId = Column(Integer, ForeignKey("act_registro_activo_empresa.id"), nullable=False)

    fechaCertificacion = Column(Date, nullable=False)
    fechaVencimiento = Column(Date, nullable=False)
    entidadCertificadora = Column(String(150), nullable=False)
    numeroCertificado = Column(String(100), unique=True, nullable=False)
    descripcion = Column(String(255))
    activo = Column(Boolean, default=True)

    registro_activo = relationship("ActRegistroActivoEmpresa", back_populates="certificaciones")

from sqlalchemy import Column, Integer, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.config.database import Base

class ActAprobadorInspeccion(Base):
    __tablename__ = "act_aprobador_inspeccion"

    id = Column(Integer, primary_key=True, index=True)
    tipoInspeccionId = Column(Integer, ForeignKey("act_tipo_inspeccion.id"), nullable=False)
    aprobadorId = Column(Integer, ForeignKey("com_usuario.id"), nullable=False)
    activo = Column(Boolean, default=True)

    tipo_inspeccion = relationship("ActTipoInspeccion", back_populates="aprobadores")
    aprobador = relationship("ComUsuario", backref="tipos_inspeccion_que_aprueba")

    __table_args__ = (
        UniqueConstraint("tipoInspeccionId", "aprobadorId", name="uq_tipo_aprobador"),
    )

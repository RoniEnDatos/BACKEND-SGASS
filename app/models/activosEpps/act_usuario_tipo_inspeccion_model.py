from sqlalchemy import Column, Integer, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.config.database import Base

class ActUsuarioTipoInspeccion(Base):
    __tablename__ = "act_usuario_tipo_inspeccion"

    id = Column(Integer, primary_key=True, index=True)
    usuarioId = Column(Integer, ForeignKey("com_usuario.id"), nullable=False)
    tipoInspeccionId = Column(Integer, ForeignKey("act_tipo_inspeccion.id"), nullable=False)
    activo = Column(Boolean, default=True)

    usuario = relationship("ComUsuario", back_populates="accesos_tipo_inspeccion")
    tipo_inspeccion = relationship("ActTipoInspeccion", back_populates="usuarios_con_acceso")

    __table_args__ = (
        UniqueConstraint("usuarioId", "tipoInspeccionId", name="uq_usuario_tipo_inspeccion"),
    )

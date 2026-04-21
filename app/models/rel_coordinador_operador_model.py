from sqlalchemy import Column, Integer, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base


class RelCoordinadorOperador(Base):
    """
    Relación entre un Coordinador y los Operadores que tiene a cargo.
    """
    __tablename__ = "rel_coordinador_operador"

    id = Column(Integer, primary_key=True, index=True)

    coordinadorId = Column(Integer, ForeignKey("com_usuario.id"), nullable=False)
    operadorId = Column(Integer, ForeignKey("com_usuario.id"), nullable=False)

    activo = Column(Boolean, default=True)

    # Relaciones inversas
    coordinador = relationship(
        "ComUsuario",
        back_populates="operadores_asignados",
        foreign_keys=[coordinadorId]
    )

    operador = relationship(
        "ComUsuario",
        back_populates="coordinadores_asignados_operador",
        foreign_keys=[operadorId]
    )

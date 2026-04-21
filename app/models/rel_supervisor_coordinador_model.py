from sqlalchemy import Column, Integer, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base


class RelSupervisorCoordinador(Base):
    """
    Relación entre un Supervisor y los Coordinadores que tiene a cargo.
    """
    __tablename__ = "rel_supervisor_coordinador"

    id = Column(Integer, primary_key=True, index=True)

    supervisorId = Column(Integer, ForeignKey("com_usuario.id"), nullable=False)
    coordinadorId = Column(Integer, ForeignKey("com_usuario.id"), nullable=False)

    activo = Column(Boolean, default=True)

    # Relaciones inversas
    supervisor = relationship(
        "ComUsuario",
        back_populates="coordinadores_asignados",
        foreign_keys=[supervisorId]
    )

    coordinador = relationship(
        "ComUsuario",
        back_populates="supervisores_asignados",
        foreign_keys=[coordinadorId]
    )

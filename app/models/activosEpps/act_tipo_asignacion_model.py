from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from app.config.database import Base

class ActTipoAsignacion(Base):
    """
    Catálogo de tipos de asignación de EPP.
    Controla el motivo por el cual se asigna un EPP al usuario.
    """
    __tablename__ = "act_tipo_asignacion"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False, unique=True)
    activo = Column(Boolean, default=True)

    # Relación inversa a las asignaciones
    asignaciones = relationship(
        "ActAsignacionUsuario",
        back_populates="tipo_asignacion"
    )

    def __repr__(self):
        return f"<ActTipoAsignacion(nombre={self.nombre})>"

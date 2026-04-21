from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from app.config.database import Base


class ComCargo(Base):
    """
    Modelo de cargos del sistema.
    """
    __tablename__ = "com_cargo"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False, unique=True)
    activo = Column(Boolean, default=True)

    # Relación inversa con usuarios
    usuarios = relationship("ComUsuario", back_populates="cargo")

    def __repr__(self):
        return f"<ComCargo(cargoNombre={self.cargoNombre})>"

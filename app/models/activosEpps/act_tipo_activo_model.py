from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from app.config.database import Base

class ActTipoActivo(Base):
    __tablename__ = "act_tipo_activo"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False, unique=True)
    descripcion = Column(String(255))
    activo = Column(Boolean, default=True)

    catalogos = relationship("ActCatalogoActivo", back_populates="tipo_activo")

    def __repr__(self):
        return f"<ActTipoActivo(nombre={self.nombre})>"

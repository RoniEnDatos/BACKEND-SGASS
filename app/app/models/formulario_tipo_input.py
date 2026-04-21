from sqlalchemy import Column, Integer, String, Boolean
from app.config.database import Base

class FormularioTipoInput(Base):
    __tablename__ = "formulario_tipo_input"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False, unique=True)
    tipoHTML = Column(String(50), nullable=False)
    descripcion = Column(String(255))
    activo = Column(Boolean, default=True)

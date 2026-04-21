from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base


class SgasHojaRuta(Base):
    __tablename__ = "sgas_hoja_ruta"

    # ==========================================================
    # CAMPOS
    # ==========================================================
    id = Column(Integer, primary_key=True, index=True)

    procesoId = Column(
        Integer,
        ForeignKey("sgas_proceso.id"),
        nullable=False
    )

    tipoInputId = Column(
        Integer,
        ForeignKey("formulario_tipo_input.id"),
        nullable=False
    )

    pregunta = Column(String(500), nullable=False)

    cantidadFoto = Column(Integer, default=0, nullable=False)

    activo = Column(Boolean, default=True)

    # ==========================================================
    # RELACIONES
    # ==========================================================
    proceso = relationship("SgasProceso", back_populates="hojas_ruta")
    tipo_input = relationship("FormularioTipoInput")
    opciones = relationship("SgasHojaRutaOpcion", back_populates="hoja_ruta")

    # ==========================================================
    # REPRESENTACIÓN
    # ==========================================================
    def __repr__(self):
        return (
            f"<SgasHojaRuta(id={self.id}, procesoId={self.procesoId}, "
            f"pregunta={self.pregunta}, tipoInputId={self.tipoInputId})>"
        )
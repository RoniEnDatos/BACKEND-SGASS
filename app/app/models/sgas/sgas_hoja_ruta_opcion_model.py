from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base


class SgasHojaRutaOpcion(Base):
    __tablename__ = "sgas_hoja_ruta_opcion"

    # ==========================================================
    # CAMPOS
    # ==========================================================
    id = Column(Integer, primary_key=True, index=True)

    hojaRutaId = Column(
        Integer,
        ForeignKey("sgas_hoja_ruta.id"),
        nullable=False
    )

    opcion = Column(String(150), nullable=False)

    activo = Column(Boolean, default=True)

    # ==========================================================
    # RELACIONES
    # ==========================================================
    hoja_ruta = relationship("SgasHojaRuta", back_populates="opciones")

    # ==========================================================
    # REPRESENTACIÓN
    # ==========================================================
    def __repr__(self):
        return (
            f"<SgasHojaRutaOpcion(id={self.id}, hojaRutaId={self.hojaRutaId}, "
            f"opcion={self.opcion})>"
        )
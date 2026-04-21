from sqlalchemy import Column, Integer, Boolean, ForeignKey, Numeric, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.config.database import Base


class SgasReporte(Base):
    __tablename__ = "sgas_reporte"

    # ==========================================================
    # CAMPOS
    # ==========================================================
    id = Column(Integer, primary_key=True, index=True)

    usuarioId = Column(
        Integer,
        ForeignKey("com_usuario.id"),
        nullable=False
    )

    procesoId = Column(
        Integer,
        ForeignKey("sgas_proceso.id"),
        nullable=False
    )

    subAreaId = Column(
        Integer,
        ForeignKey("com_sub_area.id"),
        nullable=False
    )

    latitud = Column(Numeric(10, 7), nullable=True)
    longitud = Column(Numeric(10, 7), nullable=True)

    fechaRegistro = Column(
        DateTime,
        nullable=False,
        server_default=func.now()
    )

    activo = Column(Boolean, default=True)

    # ==========================================================
    # RELACIONES
    # ==========================================================
    usuario = relationship("ComUsuario")
    proceso = relationship("SgasProceso")
    sub_area = relationship("ComSubArea")

    detalles = relationship(
        "SgasReporteDetalle",
        back_populates="reporte",
        cascade="all, delete-orphan"
    )

    fotos = relationship(
        "SgasReporteFoto",
        back_populates="reporte",
        cascade="all, delete-orphan"
    )

    # ==========================================================
    # REPRESENTACIÓN
    # ==========================================================
    def __repr__(self):
        return (
            f"<SgasReporte(id={self.id}, usuarioId={self.usuarioId}, "
            f"procesoId={self.procesoId}, subAreaId={self.subAreaId})>"
        )
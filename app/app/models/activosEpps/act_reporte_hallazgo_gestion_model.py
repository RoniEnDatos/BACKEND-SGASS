from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.config.database import Base


class ActReporteHallazgoGestion(Base):
    """
    Gestión del hallazgo generado en una inspección.
    Un hallazgo se gestiona a nivel del EPP (registroActivoId),
    no por cada pregunta fallada.
    """
    __tablename__ = "act_reporte_hallazgo_gestion"

    id = Column(Integer, primary_key=True, index=True)

    # El hallazgo pertenece a un reporte
    reporteId = Column(Integer, ForeignKey("act_reporte.id"), nullable=False)

    # NUEVO: El hallazgo pertenece al EPP
    registroActivoId = Column(Integer, ForeignKey("act_registro_activo_empresa.id"), nullable=False)

    # Estado actual del flujo
    estadoActualId = Column(
        Integer,
        ForeignKey("reporte_hallazgo_estado.id"),
        nullable=False
    )

    # Responsable actual (coordinador/inspector/operativo)
    responsableId = Column(Integer, ForeignKey("com_usuario.id"), nullable=False)
    requiereReemplazo = Column(Boolean, nullable=True)
    numeroReserva = Column(String(100), nullable=True)
    evidenciaFotoUrl = Column(String(255), nullable=True)
    evidenciaSubidaPorId = Column(Integer, ForeignKey("com_usuario.id"), nullable=True)
    reemplazoAsignacionId = Column(Integer, ForeignKey("act_asignacion_usuario.id"), nullable=True)
    fechaCierre = Column(DateTime, nullable=True)
    descripcionNoRequiereReemplazo = Column(String(500), nullable=True)
    activo = Column(Boolean, default=True)

    # ============================
    # Relaciones ORM
    # ============================

    reporte = relationship("ActReporte", back_populates="hallazgos_gestion")
    registro_activo = relationship("ActRegistroActivoEmpresa")  # ← EPP afectado
    estado_actual = relationship("ReporteHallazgoEstado", back_populates="gestiones")
    responsable = relationship("ComUsuario", foreign_keys=[responsableId])
    evidencia_subida_por = relationship("ComUsuario", foreign_keys=[evidenciaSubidaPorId])
    reemplazo_asignacion = relationship("ActAsignacionUsuario", foreign_keys=[reemplazoAsignacionId])

    def __repr__(self):
        return f"<HallazgoGestion(id={self.id}, registroActivoId={self.registroActivoId}, estado={self.estadoActualId})>"

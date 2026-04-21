# ============================================================
# MODELO: ActAsignacionUsuario
# - Registra la asignación y devolución de EPP a un usuario
# - Ahora usa DateTime para precisión total (fecha + hora)
# - fechaAsignacion se completa cuando el autor sube evidencia
# - fechaDevolucion se completa cuando el coordinador marca reemplazo
# ============================================================

from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.config.database import Base

class ActAsignacionUsuario(Base):
    __tablename__ = "act_asignacion_usuario"

    id = Column(Integer, primary_key=True, index=True)

    # Relación con el EPP registrado
    registroActivoId = Column(Integer, ForeignKey("act_registro_activo_empresa.id"), nullable=False)

    # Usuario que recibe el EPP
    usuarioId = Column(Integer, ForeignKey("com_usuario.id"), nullable=False)

    # Tipo de asignación (1 inicial, 2 reposición, etc.)
    tipoAsignacionId = Column(Integer, ForeignKey("act_tipo_asignacion.id"), nullable=False)

    # Usuario que registra la acción (coordinador)
    usuarioAsignaId = Column(Integer, ForeignKey("com_usuario.id"), nullable=False)

    # ------------------------------------------------------------
    # FECHAS
    # ------------------------------------------------------------
    # Fecha en la que el usuario recibe oficialmente el EPP
    fechaAsignacion = Column(DateTime, nullable=True)

    # Fecha en la que el EPP anterior fue devuelto
    # (se llena cuando el coordinador marca reemplazo)
    fechaDevolucion = Column(DateTime, nullable=True)

    # ------------------------------------------------------------
    # INFORMACIÓN ADICIONAL
    # ------------------------------------------------------------
    condicionEntrega = Column(String(100))
    descripcion = Column(String(255))

    # Activo = True cuando el EPP está vigente y asignado
    activo = Column(Boolean, default=True)

    # ------------------------------------------------------------
    # RELACIONES
    # ------------------------------------------------------------
    registro_activo = relationship(
        "ActRegistroActivoEmpresa",
        back_populates="asignaciones"
    )

    usuario = relationship(
        "ComUsuario",
        back_populates="asignaciones_recibidas",
        foreign_keys=[usuarioId]
    )

    usuario_asigna = relationship(
        "ComUsuario",
        back_populates="asignaciones_realizadas",
        foreign_keys=[usuarioAsignaId]
    )

    tipo_asignacion = relationship(
        "ActTipoAsignacion",
        back_populates="asignaciones"
    )

from sqlalchemy.orm import relationship
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime
from sqlalchemy.sql import func
from app.config.database import Base

class ComUsuario(Base):
    __tablename__ = "com_usuario"

    id = Column(Integer, primary_key=True, index=True)
    empresaId = Column(Integer, ForeignKey("com_empresa.id"), nullable=False)
    cargoId = Column(Integer, ForeignKey("com_cargo.id"), nullable=False)

    nombre = Column(String(100), nullable=False)
    apellidos = Column(String(100), nullable=False)
    usuario = Column(String(50), unique=True, nullable=False)
    contrasenia = Column(String(200), nullable=False)
    activo = Column(Boolean, default=True)

    # ----------------------------
    # Empresa / cargo
    # ----------------------------
    empresa = relationship("ComEmpresa", back_populates="usuarios")
    cargo = relationship("ComCargo", back_populates="usuarios")

    # ----------------------------
    # Inspecciones
    # ----------------------------
    reportes = relationship("ActReporte", back_populates="usuario")
    accesos_tipo_inspeccion = relationship("ActUsuarioTipoInspeccion", back_populates="usuario")

    # ----------------------------
    # Asignaciones EPP
    # ----------------------------
    asignaciones_recibidas = relationship(
        "ActAsignacionUsuario",
        back_populates="usuario",
        foreign_keys="[ActAsignacionUsuario.usuarioId]"
    )

    asignaciones_realizadas = relationship(
        "ActAsignacionUsuario",
        back_populates="usuario_asigna",
        foreign_keys="[ActAsignacionUsuario.usuarioAsignaId]"
    )

    # ----------------------------
    # Supervisor → Coordinadores
    # ----------------------------
    coordinadores_asignados = relationship(
        "RelSupervisorCoordinador",
        back_populates="supervisor",
        foreign_keys="[RelSupervisorCoordinador.supervisorId]"
    )

    supervisores_asignados = relationship(
        "RelSupervisorCoordinador",
        back_populates="coordinador",
        foreign_keys="[RelSupervisorCoordinador.coordinadorId]"
    )

    # ----------------------------
    # Coordinador → Operadores
    # ----------------------------
    operadores_asignados = relationship(
        "RelCoordinadorOperador",
        back_populates="coordinador",
        foreign_keys="[RelCoordinadorOperador.coordinadorId]"
    )

    coordinadores_asignados_operador = relationship(
        "RelCoordinadorOperador",
        back_populates="operador",
        foreign_keys="[RelCoordinadorOperador.operadorId]"
    )

    # ----------------------------
    # Aprobaciones finales de reportes
    # ----------------------------
    reportes_recibidos = relationship(
    "ActReporteDestinatario",
    back_populates="usuario_destino",
    cascade="all, delete-orphan"
)
    cuadrillas_asignadas = relationship("CuadrillaUsuario", back_populates="usuario")


    def __repr__(self):
        return f"<ComUsuario(nombre={self.nombre})>"

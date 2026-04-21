from .empresa_model import ComEmpresa
from .usuario_model import ComUsuario
from .formulario_tipo_input import FormularioTipoInput
from .com_cargo_model import ComCargo
from .rel_supervisor_coordinador_model import RelSupervisorCoordinador
from .rel_coordinador_operador_model import RelCoordinadorOperador
from .area_model import ComArea
from .sub_area_model import ComSubArea

# Modelos de activos y EPP
from .activosEpps import (
    ActTipoActivo,
    ActCatalogoActivo,
    ActCatalogoActivoPregunta,
    ActCatalogoInspeccion,
    ActRegistroActivoEmpresa,
    ActAsignacionUsuario,
    ActCertificacionActivo,
    ActReporte,
    ActReporteDetalle,
    ActReporteFoto,
    ActReporteDestinatario,
    ActTipoInspeccion,
    ActUsuarioTipoInspeccion,
    ActAprobadorInspeccion,
)
from .cuadrillas import(
    EmpresaCuadrilla,
    CuadrillaTipoPermiso,
    CuadrillaAsignacionPermiso,
    CuadrillaUsuario
)
# Modelos SGAS
from .sgas import (
    SgasProceso,
    SgasHojaRuta,
    SgasHojaRutaOpcion,
    SgasReporte,
    SgasReporteDetalle,
    SgasReporteFoto,
)
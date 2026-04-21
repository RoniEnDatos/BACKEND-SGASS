import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

# === RUTAS ===
from app.routes.usuario_routes import router as usuario_router
from app.routes.auth_routes import router as auth_router
from app.routes.asignacion_activo_routes import router as asignacion_activo_router
from app.routes.inspeccion_routes import router as inspeccion_router
from app.routes.inspeccion_registro_routes import router as inspeccion_registro_router
from app.routes.inspeccion_aprobacion_routes import router as inspeccion_aprobacion_router
from app.routes.inspeccion_reportes_historial_routes import router as inspeccion_historial_router
from app.routes.hallazgo_routes import router as hallazgo_router
from app.routes.inspeccion_indicadores_routes import router as inspeccion_indicadores_router
from app.routes.cuadrilla.asignacion_permiso_routes import router as cuadrilla_asignacion_permiso_router
from app.routes.cuadrilla.me_routes import router as cuadrilla_me_router
from app.routes.area_routes import router as area_router
from app.routes.sub_area_routes import router as sub_area_router
from app.routes.sgas_proceso_routes import router as sgas_proceso_router
from app.routes.sgas_registro_routes import router as sgas_registro_router
from app.routes.sgas_historial_routes import router as sgas_historial_router

# === CARGAR VARIABLES ===
load_dotenv()

# === CONFIG APP ===
app = FastAPI(
    title="API del área comercial",
    description="API para gestión comercial (usuarios, inspecciones, EPPs, etc.)",
    version="1.0.0",
)

# === CONFIGURAR CORS ===
frontend_origin = os.getenv("FRONTEND_ORIGIN")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# === SERVIR ARCHIVOS ESTÁTICOS (fotos) ===
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")

if os.path.exists(UPLOAD_DIR):
    app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
else:
    print(" Carpeta /uploads no encontrada — crea app/uploads/ para servir imágenes")

# === ENDPOINT BASE ===
@app.get("/")
def root():
    return {"message": "API funcionando correctamente"}

# === RUTAS ===
app.include_router(usuario_router, prefix="/api/usuarios", tags=["Usuarios"])
app.include_router(auth_router, prefix="/api/auth", tags=["Autenticación"])
app.include_router(asignacion_activo_router, prefix="/api/asignacionActivo", tags=["Asignación de Activos"])
app.include_router(inspeccion_router, prefix="/api/inspeccion", tags=["Inspecciones"])
app.include_router(inspeccion_registro_router, prefix="/api/inspeccion", tags=["Inspección - Registro"])
app.include_router(inspeccion_aprobacion_router, prefix="/api/inspeccion")
app.include_router(inspeccion_historial_router, prefix="/api/inspeccion")
app.include_router(hallazgo_router, prefix="/api")
app.include_router(inspeccion_indicadores_router, prefix="/api")
app.include_router(cuadrilla_asignacion_permiso_router, prefix="/api/cuadrilla/asignacionPermiso", tags=["Cuadrilla - permisos"])
app.include_router(cuadrilla_me_router, prefix="/api/cuadrilla/me", tags=["Cuadrilla"])
app.include_router(area_router, prefix="/api/areas", tags=["Áreas"])
app.include_router(sub_area_router, prefix="/api/subareas", tags=["Subáreas"])
app.include_router(sgas_proceso_router, prefix="/api/sgas", tags=["SGAS"])
app.include_router(sgas_registro_router, prefix="/api/sgas", tags=["SGAS"])
app.include_router(sgas_historial_router, prefix="/api/sgas", tags=["SGAS"])
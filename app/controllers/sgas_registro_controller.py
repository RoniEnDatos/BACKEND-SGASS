import json
import os
import uuid

from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session
from typing import List

from app.models.sgas.sgas_reporte_model import SgasReporte
from app.models.sgas.sgas_reporte_detalle_model import SgasReporteDetalle
from app.models.sgas.sgas_reporte_foto_model import SgasReporteFoto


# ==========================================================
# CONFIGURACIÓN DE DIRECTORIO DE FOTOS SGAS
# ==========================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_SGAS_DIR = os.path.join(BASE_DIR, "uploads", "fotos_sgas")

os.makedirs(UPLOAD_SGAS_DIR, exist_ok=True)


# ==========================================================
# GUARDAR FOTO EN DISCO Y RETORNAR URL PÚBLICA
# ==========================================================
async def guardar_foto_sgas(file: UploadFile) -> str:
    """
    Guarda una foto en app/uploads/fotos_sgas y retorna la URL pública.
    """

    if not file.filename:
        raise ValueError("Archivo sin nombre")

    extension = os.path.splitext(file.filename)[1].lower()
    nombre_unico = f"{uuid.uuid4().hex}{extension}"
    ruta_fisica = os.path.join(UPLOAD_SGAS_DIR, nombre_unico)

    contenido = await file.read()

    with open(ruta_fisica, "wb") as buffer:
        buffer.write(contenido)

    # URL pública, porque /uploads ya está montado en main.py
    url_publica = f"/uploads/fotos_sgas/{nombre_unico}"
    return url_publica


# ==========================================================
# REGISTRAR INSPECCIÓN SGAS
# ==========================================================
async def registrar_inspeccion(
    db: Session,
    data: dict,
    usuario_actual,
    fotos: List[UploadFile]
):
    try:
        respuestas = json.loads(data.get("respuestasJson", "[]"))
        fotos_meta = json.loads(data.get("fotosMetaJson", "[]"))

        if not isinstance(respuestas, list):
            raise HTTPException(
                status_code=400,
                detail="respuestasJson debe ser una lista válida"
            )

        if not isinstance(fotos_meta, list):
            raise HTTPException(
                status_code=400,
                detail="fotosMetaJson debe ser una lista válida"
            )

        # ==========================================================
        # 1. CREAR REPORTE MAESTRO
        # ==========================================================
        nuevo_reporte = SgasReporte(
            usuarioId=usuario_actual.id,
            procesoId=data.get("procesoId"),
            subAreaId=data.get("subAreaId"),
            latitud=data.get("latitud"),
            longitud=data.get("longitud"),
            activo=True
        )

        db.add(nuevo_reporte)
        db.flush()

        # ==========================================================
        # 2. GUARDAR RESPUESTAS
        # ==========================================================
        detalles = []

        for item in respuestas:
            detalle = SgasReporteDetalle(
                reporteId=nuevo_reporte.id,
                preguntaId=item.get("preguntaId"),
                respuesta=str(item.get("respuesta")) if item.get("respuesta") is not None else None
            )
            detalles.append(detalle)

        if detalles:
            db.bulk_save_objects(detalles)

        # ==========================================================
        # 3. GUARDAR FOTOS (OPCIONAL)
        # ==========================================================
        # La metadata y los archivos deben venir en el mismo orden
        # fotos_meta[0] corresponde a fotos[0], etc.
        # ==========================================================
        fotos_model = []

        if len(fotos_meta) != len(fotos):
            raise HTTPException(
                status_code=400,
                detail="La cantidad de metadatos de fotos no coincide con la cantidad de archivos"
            )

        for meta, archivo in zip(fotos_meta, fotos):
            if archivo and archivo.filename:
                url_foto = await guardar_foto_sgas(archivo)

                foto_model = SgasReporteFoto(
                    reporteId=nuevo_reporte.id,
                    preguntaId=meta.get("preguntaId"),
                    foto=url_foto
                )
                fotos_model.append(foto_model)

        if fotos_model:
            db.bulk_save_objects(fotos_model)

        # ==========================================================
        # 4. CONFIRMAR TRANSACCIÓN
        # ==========================================================
        db.commit()

        return {
            "message": "Inspección registrada correctamente",
            "reporteId": nuevo_reporte.id,
            "totalRespuestas": len(detalles),
            "totalFotos": len(fotos_model)
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Error al registrar inspección: {str(e)}"
        )
from fastapi import APIRouter, Depends, Form, File, UploadFile
from sqlalchemy.orm import Session
from typing import List, Optional

from app.controllers.sgas_registro_controller import registrar_inspeccion
from app.core.auth_dependencies import get_db, get_current_user

router = APIRouter(
    dependencies=[Depends(get_current_user)]
)


@router.post("/registrar")
async def crear_inspeccion(
    procesoId: int = Form(...),
    subAreaId: int = Form(...),
    latitud: Optional[float] = Form(None),
    longitud: Optional[float] = Form(None),
    respuestasJson: str = Form(...),
    fotosMetaJson: Optional[str] = Form("[]"),
    fotos: List[UploadFile] = File(default=[]),
    db: Session = Depends(get_db),
    usuario_actual=Depends(get_current_user)
):
    data = {
        "procesoId": procesoId,
        "subAreaId": subAreaId,
        "latitud": latitud,
        "longitud": longitud,
        "respuestasJson": respuestasJson,
        "fotosMetaJson": fotosMetaJson,
    }

    return await registrar_inspeccion(
        db=db,
        data=data,
        usuario_actual=usuario_actual,
        fotos=fotos
    )
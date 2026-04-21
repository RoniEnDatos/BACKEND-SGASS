from fastapi import HTTPException
from app.models.usuario_model import ComUsuario

def validar_acceso(user: ComUsuario, cargos_bloqueados: list[int]):
    """
    Valida el acceso según cargoId del usuario autenticado.
    'user' llega desde get_current_user (ya autenticado).
    """
    # Verifica si su cargo está bloqueado
    if user.cargoId in cargos_bloqueados:
        raise HTTPException(
            status_code=403,
            detail="No tienes permiso para acceder a esta sección."
        )

    return True

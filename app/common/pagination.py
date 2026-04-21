# app/common/pagination.py

from math import ceil
from sqlalchemy.orm import Query


# ==========================================================
# PAGINACIÓN ESTÁNDAR PARA TODA LA APLICACIÓN
# ==========================================================
# Responsabilidad:
# - Centralizar la lógica de paginación
# - Garantizar formato uniforme en todas las respuestas
# - Evitar duplicación de código en controllers
#
# Este módulo NO conoce FastAPI
# Este módulo NO lanza HTTPException
# ==========================================================


def paginate(
    query: Query,
    page: int = 1,
    limit: int = 10
) -> dict:
    """
    Aplica paginación a una query SQLAlchemy.

    Parámetros:
    - query: Query SQLAlchemy ya filtrada
    - page: número de página (1-based)
    - limit: cantidad de registros por página

    Retorna:
    - dict con estructura estándar:
      {
        "data": [...],
        "pagination": {
            "page": int,
            "limit": int,
            "total": int,
            "totalPages": int
        }
      }
    """

    # Asegurar valores mínimos
    if page < 1:
        page = 1

    if limit < 1:
        limit = 10

    # Total de registros sin paginar
    total = query.count()

    # Calcular total de páginas
    total_pages = ceil(total / limit) if total > 0 else 1

    # Aplicar offset y limit
    items = (
        query
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    return {
        "data": items,
        "pagination": {
            "page": page,
            "limit": limit,
            "total": total,
            "totalPages": total_pages
        }
    }

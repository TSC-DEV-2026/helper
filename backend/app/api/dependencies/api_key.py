from fastapi import Header

from app.core.config import settings
from app.core.exceptions import AppError


def require_internal_key(x_api_key: str | None = Header(default=None, alias="X-Api-Key")) -> None:
    expected = (settings.INTERNAL_API_KEY or "").strip()
    if not expected:
        raise AppError(503, "INTERNAL_API_KEY não configurada")
    if not x_api_key or x_api_key != expected:
        raise AppError(401, "Não autorizado")

from dataclasses import dataclass

from fastapi import Header
from jwt.exceptions import InvalidTokenError as JWTError

from app.core.exceptions import AppError
from app.core.security import decode_widget_token


@dataclass
class WidgetActor:
    person_id: int
    full_name: str
    company_label: str
    tenant_id: int


def require_widget(authorization: str | None = Header(default=None)) -> WidgetActor:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise AppError(401, "Não autenticado")
    token = authorization.split(" ", 1)[1].strip()
    if not token:
        raise AppError(401, "Não autenticado")
    try:
        payload = decode_widget_token(token)
    except JWTError:
        raise AppError(401, "Sessão do chat expirada") from None
    try:
        person_id = int(payload["sub"])
        tenant_id = int(payload["tenant_id"])
    except (KeyError, TypeError, ValueError) as exc:
        raise AppError(401, "Sessão do chat inválida") from exc
    return WidgetActor(
        person_id=person_id,
        full_name=str(payload.get("name") or ""),
        company_label=str(payload.get("company_label") or ""),
        tenant_id=tenant_id,
    )

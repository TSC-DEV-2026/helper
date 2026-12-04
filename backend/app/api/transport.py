from fastapi import Request
from fastapi.responses import JSONResponse

from app.api.cookies import set_auth_cookies
from app.api.responses import json_data
from app.core.security import refresh_cookie
from app.services.auth_service import IssuedSession


def use_cookie_transport(request: Request) -> bool:
    """O Helper só tem o site (cookie). Bearer é aceito apenas como leitura do access (ex.: Swagger)."""
    return True


def read_refresh(request: Request, body_token: str | None) -> str | None:
    return request.cookies.get(refresh_cookie()) or None


def respond_session(request: Request, issued: IssuedSession, status_code: int = 200) -> JSONResponse:
    response = json_data(issued.view.model_dump(mode="json"), status_code=status_code)
    set_auth_cookies(response, issued)
    return response

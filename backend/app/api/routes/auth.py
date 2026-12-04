from fastapi import APIRouter, Depends, Request

from app.api.cookies import clear_auth_cookies, no_store
from app.api.dependencies.auth import get_actor, optional_actor
from app.api.dependencies.services import get_auth_service
from app.api.responses import json_data
from app.api.transport import read_refresh, respond_session
from app.core.account_limit import check_account_limit
from app.core.exceptions import AppError
from app.core.limiter import limiter
from app.schemas.auth import LoginIn, SessionOut
from app.schemas.common import Envelope
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


def _label(request: Request) -> str | None:
    agent = request.headers.get("user-agent", "").strip()
    return agent[:255] or None


@router.post(
    "/login",
    response_model=Envelope[SessionOut],
    summary="Login",
    description=(
        "CPF e senha conferidos no Auther. Só entra quem tem vínculo ativo no Helper "
        "(admin ou atendente). Grava os cookies de sessão."
    ),
)
@limiter.limit("10/minute")
def login(request: Request, body: LoginIn, service: AuthService = Depends(get_auth_service)):
    check_account_limit("login", body.cpf)
    issued = service.login(body.cpf, body.password, label=_label(request))
    return no_store(respond_session(request, issued))


@router.post(
    "/refresh",
    response_model=Envelope[SessionOut],
    summary="Renovar sessão",
    description="Usa o cookie de refresh. Confere auth_version no Auther e o vínculo ativo. A resposta não traz JWT.",
)
@limiter.limit("30/minute")
def refresh_session(request: Request, service: AuthService = Depends(get_auth_service)):
    raw = read_refresh(request, None)
    if not raw:
        raise AppError(401, "Não autenticado")
    return no_store(respond_session(request, service.refresh(raw, label=_label(request))))


@router.post(
    "/logout",
    response_model=Envelope[None],
    summary="Sair deste aparelho",
    description="Revoga só a sessão corrente e apaga os cookies.",
)
def logout(request: Request, service: AuthService = Depends(get_auth_service)):
    actor = optional_actor(request)
    if actor is not None:
        service.logout(actor.person_id, sid=actor.sid)
    response = no_store(json_data(None))
    clear_auth_cookies(response)
    return response


@router.post(
    "/logout-all",
    response_model=Envelope[None],
    summary="Sair de todos os aparelhos",
    description="Revoga todas as sessões locais da pessoa.",
)
@limiter.limit("10/minute")
def logout_all(request: Request, service: AuthService = Depends(get_auth_service)):
    actor = get_actor(request)
    service.logout_all(actor.person_id)
    response = no_store(json_data(None))
    clear_auth_cookies(response)
    return response


@router.get(
    "/me",
    response_model=Envelope[SessionOut],
    summary="Sessão atual",
    description="Nome, e-mail, CPF e papel da pessoa logada.",
)
def me(request: Request, service: AuthService = Depends(get_auth_service)):
    actor = get_actor(request)
    view = service.session_view(actor.person_id)
    return json_data(view.model_dump(mode="json"))

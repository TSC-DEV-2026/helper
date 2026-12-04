from fastapi import APIRouter, Depends, Request

from app.api.cookies import clear_auth_cookies, no_store
from app.api.dependencies.auth import get_actor, optional_actor
from app.api.dependencies.services import get_auth_service
from app.api.responses import json_data
from app.api.transport import read_refresh, respond_session, use_cookie_transport
from app.core.account_limit import check_account_limit
from app.core.exceptions import AppError
from app.core.limiter import limiter
from app.schemas.auth import ChangePasswordIn, ForgotIn, LoginIn, ResetIn, SessionOut
from app.schemas.common import Envelope, MessageOut
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])

FORGOT_MESSAGE = "Se o e-mail existir, enviaremos as instruções."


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


@router.post(
    "/forgot-password",
    response_model=Envelope[MessageOut],
    summary="Esqueci a senha",
    description="Repassa o e-mail ao Auther. A resposta é a mesma exista ou não o e-mail.",
)
@limiter.limit("10/minute")
def forgot_password(request: Request, body: ForgotIn, service: AuthService = Depends(get_auth_service)):
    check_account_limit("forgot", str(body.email))
    service.forgot(str(body.email))
    return json_data(MessageOut(message=FORGOT_MESSAGE).model_dump(mode="json"))


@router.post(
    "/reset-password",
    response_model=Envelope[None],
    summary="Redefinir senha",
    description="Repassa o token e a senha nova ao Auther.",
)
@limiter.limit("10/minute")
def reset_password(request: Request, body: ResetIn, service: AuthService = Depends(get_auth_service)):
    service.reset_password(body.token, body.new_password)
    return no_store(json_data(None))


@router.post(
    "/change-password",
    response_model=Envelope[None],
    summary="Trocar senha",
    description="Repassa a senha atual e a nova ao Auther e revoga as sessões locais.",
)
@limiter.limit("10/minute")
def change_password(
    request: Request,
    body: ChangePasswordIn,
    service: AuthService = Depends(get_auth_service),
):
    actor = get_actor(request)
    service.change_password(actor.person_id, body.current_password, body.new_password)
    response = no_store(json_data(None))
    if use_cookie_transport(request):
        clear_auth_cookies(response)
    return response

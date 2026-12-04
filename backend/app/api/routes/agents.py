from fastapi import APIRouter, Depends, Query

from app.api.dependencies.auth import Actor, require_admin
from app.api.dependencies.services import get_agent_service
from app.api.responses import json_data
from app.api.serialization import dump_one, dump_page
from app.schemas.agent import AgentCreate, AgentOut, AgentUpdate
from app.schemas.common import Envelope, Page
from app.services.agent_service import AgentService

router = APIRouter(prefix="/agents", tags=["agents"])


def _blank(value: str | None) -> str | None:
    if value is None or not value.strip():
        return None
    return value.strip()


@router.get(
    "",
    response_model=Envelope[Page[AgentOut]],
    summary="Listar atendentes",
    description="Somente admin. Paginada. Filtros nomeados: role, active, person_id.",
)
def list_agents(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    fields: str | None = Query(default=None, max_length=500),
    role: str | None = Query(default=None, max_length=16),
    active: bool | None = Query(default=None),
    person_id: int | None = Query(default=None, ge=1),
    _actor: Actor = Depends(require_admin),
    service: AgentService = Depends(get_agent_service),
):
    items, total = service.list(role=_blank(role), active=active, person_id=person_id, page=page, limit=limit)
    return json_data(dump_page(items, total, page, limit, AgentOut, fields))


@router.get(
    "/{agent_id}",
    response_model=Envelope[AgentOut],
    summary="Detalhe do atendente",
    description="Somente admin.",
)
def get_agent(
    agent_id: int,
    fields: str | None = Query(default=None, max_length=500),
    _actor: Actor = Depends(require_admin),
    service: AgentService = Depends(get_agent_service),
):
    return json_data(dump_one(service.get(agent_id), AgentOut, fields))


@router.post(
    "",
    response_model=Envelope[AgentOut],
    summary="Cadastrar atendente",
    description="Somente admin. Acha ou cria a pessoa no Auther (sem senha, convite por e-mail) e grava o vínculo local.",
    status_code=201,
)
def create_agent(
    body: AgentCreate,
    _actor: Actor = Depends(require_admin),
    service: AgentService = Depends(get_agent_service),
):
    return json_data(dump_one(service.create(body), AgentOut, None), status_code=201)


@router.put(
    "/{agent_id}",
    response_model=Envelope[AgentOut],
    summary="Atualizar atendente",
    description=(
        "Somente admin. Desativa/reativa (active) ou muda o papel. "
        "O Helper precisa manter pelo menos um admin ativo."
    ),
)
def update_agent(
    agent_id: int,
    body: AgentUpdate,
    _actor: Actor = Depends(require_admin),
    service: AgentService = Depends(get_agent_service),
):
    return json_data(dump_one(service.update(agent_id, body), AgentOut, None))


@router.delete(
    "/{agent_id}",
    response_model=Envelope[None],
    summary="Excluir atendente",
    description="Somente admin. Remove o vínculo local (a pessoa continua no Auther). Não remove o último admin ativo.",
)
def delete_agent(
    agent_id: int,
    _actor: Actor = Depends(require_admin),
    service: AgentService = Depends(get_agent_service),
):
    service.delete(agent_id)
    return json_data(None)

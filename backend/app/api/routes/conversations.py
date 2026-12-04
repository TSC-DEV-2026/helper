from fastapi import APIRouter, Depends, File, Form, Query, UploadFile

from app.api.dependencies.auth import Actor, require_admin, require_member
from app.api.dependencies.services import get_conversation_service
from app.api.responses import json_data
from app.api.serialization import dump_one, dump_page
from app.core.exceptions import AppError
from app.schemas.common import Envelope, Page
from app.schemas.conversation import (
    ConversationCreate,
    ConversationDetailOut,
    ConversationOut,
    ConversationUpdate,
    MessageCreate,
    MessageOut,
)
from app.services.conversation_service import ConversationService

router = APIRouter(prefix="/conversations", tags=["conversations"])

MAX_UPLOAD = 10 * 1024 * 1024


@router.get(
    "",
    response_model=Envelope[Page[ConversationOut]],
    summary="Listar atendimentos",
    description=(
        "Admin e atendentes. Paginada, mais recente primeiro. Filtros: "
        "status (open|resolved|closed|all), company_label, q (solicitante, empresa, mensagem ou #id), "
        "assignee_person_id, requester_person_id."
    ),
)
def list_conversations(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    fields: str | None = Query(default=None, max_length=500),
    status: str = Query("open", max_length=16),
    company_label: str | None = Query(default=None, max_length=255),
    q: str | None = Query(default=None, max_length=255),
    assignee_person_id: int | None = Query(default=None, ge=1),
    requester_person_id: int | None = Query(default=None, ge=1),
    _actor: Actor = Depends(require_member),
    service: ConversationService = Depends(get_conversation_service),
):
    items, total = service.list(
        status=status,
        assignee_person_id=assignee_person_id,
        requester_person_id=requester_person_id,
        company_label=company_label,
        q=q,
        page=page,
        limit=limit,
    )
    return json_data(dump_page(items, total, page, limit, ConversationOut, fields))


@router.get(
    "/{conversation_id}",
    response_model=Envelope[ConversationDetailOut],
    summary="Detalhe do atendimento",
    description="Conversa com mensagens. after_message_id devolve só mensagens novas (polling).",
)
def get_conversation(
    conversation_id: int,
    fields: str | None = Query(default=None, max_length=500),
    after_message_id: int | None = Query(default=None, ge=1),
    _actor: Actor = Depends(require_member),
    service: ConversationService = Depends(get_conversation_service),
):
    return json_data(dump_one(service.get(conversation_id, after_message_id=after_message_id), ConversationDetailOut, fields))


@router.post(
    "",
    response_model=Envelope[ConversationDetailOut],
    summary="Abrir atendimento",
    description=(
        "Cria uma conversa aberta. Por enquanto qualquer membro logado pode criar (teste). "
        "requester_person_id é opcional (padrão: quem chama). first_message é opcional."
    ),
    status_code=201,
)
def create_conversation(
    body: ConversationCreate,
    actor: Actor = Depends(require_member),
    service: ConversationService = Depends(get_conversation_service),
):
    created = service.create(actor.person_id, actor.role or "agent", body)
    return json_data(dump_one(created, ConversationDetailOut, None), status_code=201)


@router.post(
    "/{conversation_id}/messages",
    response_model=Envelope[MessageOut],
    summary="Enviar mensagem",
    description="Qualquer atendente ativo responde. Mensagem em conversa resolvida reabre. Encerrada bloqueia.",
    status_code=201,
)
def send_message(
    conversation_id: int,
    body: MessageCreate,
    actor: Actor = Depends(require_member),
    service: ConversationService = Depends(get_conversation_service),
):
    message = service.add_message(conversation_id, actor.person_id, actor.role or "agent", body)
    return json_data(dump_one(message, MessageOut, None), status_code=201)


@router.post(
    "/{conversation_id}/attachments",
    response_model=Envelope[MessageOut],
    summary="Enviar anexo",
    description="Imagens (png/jpeg/webp/gif), zip e rar. Máx. 10 MB.",
    status_code=201,
)
async def send_attachment(
    conversation_id: int,
    file: UploadFile = File(...),
    caption: str = Form(default=""),
    actor: Actor = Depends(require_member),
    service: ConversationService = Depends(get_conversation_service),
):
    raw = await file.read()
    if len(raw) > MAX_UPLOAD:
        raise AppError(400, "Tamanho de arquivo inválido (máx. 10 MB)")
    message = service.add_attachment(
        conversation_id,
        actor.person_id,
        actor.role or "agent",
        filename=file.filename or "arquivo",
        content_type=file.content_type or "application/octet-stream",
        body=raw,
        caption=caption,
    )
    return json_data(dump_one(message, MessageOut, None), status_code=201)


@router.put(
    "/{conversation_id}",
    response_model=Envelope[ConversationOut],
    summary="Atualizar atendimento",
    description=(
        "Altera o status (open|resolved|closed) e/ou o responsável. "
        "Enviar assignee_person_id null remove o responsável; omitir não altera."
    ),
)
def update_conversation(
    conversation_id: int,
    body: ConversationUpdate,
    actor: Actor = Depends(require_member),
    service: ConversationService = Depends(get_conversation_service),
):
    updated = service.update(conversation_id, actor.person_id, body)
    return json_data(dump_one(updated, ConversationOut, None))


@router.delete(
    "/{conversation_id}",
    response_model=Envelope[None],
    summary="Excluir atendimento",
    description="Somente admin. Apaga a conversa e suas mensagens.",
)
def delete_conversation(
    conversation_id: int,
    _actor: Actor = Depends(require_admin),
    service: ConversationService = Depends(get_conversation_service),
):
    service.delete(conversation_id)
    return json_data(None)

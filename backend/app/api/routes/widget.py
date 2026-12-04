from fastapi import APIRouter, Depends, File, Form, Query, UploadFile

from app.api.dependencies.services import get_conversation_service
from app.api.dependencies.widget_auth import WidgetActor, require_widget
from app.api.responses import json_data
from app.api.serialization import dump_one, dump_page
from app.core.exceptions import AppError
from app.schemas.common import Envelope, Page
from app.schemas.conversation import (
    ConversationDetailOut,
    ConversationOut,
    MessageCreate,
    MessageOut,
    WidgetConversationCreate,
)
from app.services.conversation_service import ConversationService

router = APIRouter(prefix="/widget", tags=["widget"])

MAX_UPLOAD = 10 * 1024 * 1024


@router.get(
    "/conversations",
    response_model=Envelope[Page[ConversationOut]],
    summary="Meus atendimentos (solicitante)",
)
def list_mine(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=50),
    status: str = Query("open", max_length=16),
    actor: WidgetActor = Depends(require_widget),
    service: ConversationService = Depends(get_conversation_service),
):
    items, total = service.list_for_requester(actor.person_id, page=page, limit=limit, status=status)
    return json_data(dump_page(items, total, page, limit, ConversationOut, None))


@router.post(
    "/conversations",
    response_model=Envelope[ConversationDetailOut],
    summary="Abrir atendimento pelo balão",
    status_code=201,
)
def create_mine(
    body: WidgetConversationCreate,
    actor: WidgetActor = Depends(require_widget),
    service: ConversationService = Depends(get_conversation_service),
):
    created = service.create_from_widget(actor.person_id, actor.full_name, actor.company_label, body)
    return json_data(dump_one(created, ConversationDetailOut, None), status_code=201)


@router.get(
    "/conversations/{conversation_id}",
    response_model=Envelope[ConversationDetailOut],
    summary="Detalhe do meu atendimento",
)
def get_mine(
    conversation_id: int,
    after_message_id: int | None = Query(default=None, ge=1),
    actor: WidgetActor = Depends(require_widget),
    service: ConversationService = Depends(get_conversation_service),
):
    detail = service.get_for_requester(conversation_id, actor.person_id, after_message_id=after_message_id)
    return json_data(dump_one(detail, ConversationDetailOut, None))


@router.post(
    "/conversations/{conversation_id}/messages",
    response_model=Envelope[MessageOut],
    summary="Enviar mensagem",
    status_code=201,
)
def send_mine(
    conversation_id: int,
    body: MessageCreate,
    actor: WidgetActor = Depends(require_widget),
    service: ConversationService = Depends(get_conversation_service),
):
    # Garante ownership
    service.get_for_requester(conversation_id, actor.person_id)
    message = service.add_message(conversation_id, actor.person_id, "requester", body)
    return json_data(dump_one(message, MessageOut, None), status_code=201)


@router.post(
    "/conversations/{conversation_id}/attachments",
    response_model=Envelope[MessageOut],
    summary="Enviar anexo",
    status_code=201,
)
async def attach_mine(
    conversation_id: int,
    file: UploadFile = File(...),
    caption: str = Form(default=""),
    actor: WidgetActor = Depends(require_widget),
    service: ConversationService = Depends(get_conversation_service),
):
    service.get_for_requester(conversation_id, actor.person_id)
    raw = await file.read()
    if len(raw) > MAX_UPLOAD:
        raise AppError(400, "Tamanho de arquivo inválido (máx. 10 MB)")
    message = service.add_attachment(
        conversation_id,
        actor.person_id,
        "requester",
        filename=file.filename or "arquivo",
        content_type=file.content_type or "application/octet-stream",
        body=raw,
        caption=caption,
    )
    return json_data(dump_one(message, MessageOut, None), status_code=201)


@router.post(
    "/conversations/{conversation_id}/close",
    response_model=Envelope[ConversationOut],
    summary="Encerrar atendimento",
)
def close_mine(
    conversation_id: int,
    actor: WidgetActor = Depends(require_widget),
    service: ConversationService = Depends(get_conversation_service),
):
    updated = service.close_for_requester(conversation_id, actor.person_id)
    return json_data(dump_one(updated, ConversationOut, None))

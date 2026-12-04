from fastapi import APIRouter, Depends

from app.api.dependencies.api_key import require_internal_key
from app.api.dependencies.services import get_conversation_service
from app.api.responses import json_data
from app.api.serialization import dump_one
from app.schemas.common import Envelope
from app.schemas.conversation import WidgetSessionCreate, WidgetSessionOut
from app.services.conversation_service import ConversationService

router = APIRouter(
    prefix="/internal",
    tags=["internal"],
    dependencies=[Depends(require_internal_key)],
)


@router.post(
    "/widget/sessions",
    response_model=Envelope[WidgetSessionOut],
    summary="Mintar sessão do widget",
    description="Chamado pelo Sistemaponto com X-Api-Key. Devolve Bearer de curta duração para o balão.",
    status_code=201,
)
def create_widget_session(
    body: WidgetSessionCreate,
    service: ConversationService = Depends(get_conversation_service),
):
    session = service.mint_widget_session(body)
    return json_data(dump_one(session, WidgetSessionOut, None), status_code=201)

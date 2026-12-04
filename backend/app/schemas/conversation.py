from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

ConversationStatus = Literal["open", "resolved"]


class MessageCreate(BaseModel):
    body: str = Field(min_length=1, max_length=5000)


class MessageOut(BaseModel):
    id: int
    conversation_id: int
    author_person_id: int
    author_name: str | None = None
    author_role: str
    body: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ConversationCreate(BaseModel):
    requester_person_id: int | None = Field(default=None, ge=1)
    requester_name: str | None = Field(default=None, max_length=255)
    company_label: str | None = Field(default=None, max_length=255)
    first_message: str | None = Field(default=None, max_length=5000)


class ConversationUpdate(BaseModel):
    status: ConversationStatus | None = None
    # Enviar assignee_person_id: null remove o responsável; omitir não altera.
    assignee_person_id: int | None = Field(default=None, ge=1)


class ConversationOut(BaseModel):
    id: int
    requester_person_id: int
    requester_name: str | None = None
    company_label: str | None = None
    status: str
    assignee_person_id: int | None = None
    assignee_name: str | None = None
    last_message_preview: str | None = None
    created_at: datetime
    updated_at: datetime
    last_message_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ConversationDetailOut(ConversationOut):
    messages: list[MessageOut] = []

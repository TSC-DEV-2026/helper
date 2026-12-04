from __future__ import annotations

import logging
from datetime import datetime, timezone

from app.core.exceptions import AppError
from app.models.conversation import Conversation
from app.models.message import Message
from app.repositories.conversation_repository import ConversationRepository
from app.repositories.membership_repository import MembershipRepository
from app.schemas.conversation import (
    ConversationCreate,
    ConversationDetailOut,
    ConversationOut,
    ConversationUpdate,
    MessageCreate,
    MessageOut,
)
from app.services.authenticator_client import AuthenticatorClient

logger = logging.getLogger("helper.conversations")

PREVIEW_MAX = 120
STATUS_FILTERS = {"open", "resolved", "all"}


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _preview(body: str | None) -> str | None:
    if not body:
        return None
    text = " ".join(body.split())
    return text if len(text) <= PREVIEW_MAX else text[: PREVIEW_MAX - 1] + "…"


class ConversationService:
    def __init__(
        self,
        conversations: ConversationRepository,
        memberships: MembershipRepository,
        authenticator: AuthenticatorClient,
    ) -> None:
        self.conversations = conversations
        self.memberships = memberships
        self.authenticator = authenticator

    # ------------------------------------------------------------------ leitura

    def list(
        self,
        *,
        status: str,
        assignee_person_id: int | None,
        requester_person_id: int | None,
        company_label: str | None,
        q: str | None,
        page: int,
        limit: int,
    ) -> tuple[list[ConversationOut], int]:
        normalized = status.strip().lower()
        if normalized not in STATUS_FILTERS:
            raise AppError(400, "Status inválido")
        rows, total = self.conversations.list_page(
            status=None if normalized == "all" else normalized,
            assignee_person_id=assignee_person_id,
            requester_person_id=requester_person_id,
            company_label=(company_label or "").strip() or None,
            q=(q or "").strip() or None,
            page=page,
            limit=limit,
        )
        previews = self.conversations.last_message_bodies([row.id for row in rows])
        names = self._names([row.assignee_person_id for row in rows if row.assignee_person_id])
        return [self._out(row, names, previews.get(row.id)) for row in rows], total

    def get(self, conversation_id: int) -> ConversationDetailOut:
        row = self._row(conversation_id)
        return self._detail(row)

    # ------------------------------------------------------------------ escrita

    def create(self, actor_person_id: int, actor_role: str, data: ConversationCreate) -> ConversationDetailOut:
        requester_id = data.requester_person_id or actor_person_id
        requester_name = (data.requester_name or "").strip() or None
        if requester_name is None:
            requester_name = self._names([requester_id]).get(requester_id)
        company_label = (data.company_label or "").strip() or None
        now = _now()
        row = self.conversations.create(
            requester_person_id=requester_id,
            requester_name=requester_name,
            company_label=company_label,
            now=now,
        )
        first = (data.first_message or "").strip()
        if first:
            self._append(row, actor_person_id, self._author_role(row, actor_person_id, actor_role), first, now)
        logger.info("conversa criada id=%s requester=%s", row.id, requester_id)
        return self._detail(row)

    def add_message(
        self,
        conversation_id: int,
        actor_person_id: int,
        actor_role: str,
        data: MessageCreate,
    ) -> MessageOut:
        row = self._row(conversation_id)
        body = data.body.strip()
        if not body:
            raise AppError(400, "A mensagem não pode ficar vazia")
        now = _now()
        reopened = row.status == "resolved"
        message = self._append(row, actor_person_id, self._author_role(row, actor_person_id, actor_role), body, now)
        if reopened:
            row.status = "open"
            self.conversations.save(row)
        names = self._names([actor_person_id])
        return self._message_out(message, names)

    def update(self, conversation_id: int, actor_person_id: int, data: ConversationUpdate) -> ConversationOut:
        row = self._row(conversation_id)
        now = _now()
        changed_status = None
        if data.status is not None and data.status != row.status:
            row.status = data.status
            changed_status = data.status
        if "assignee_person_id" in data.model_fields_set:
            target = data.assignee_person_id
            if target is not None:
                membership = self.memberships.get_by_person(target)
                if membership is None or not membership.active:
                    raise AppError(400, "Responsável inválido")
            row.assignee_person_id = target
        row.updated_at = now
        self.conversations.save(row)
        if changed_status == "resolved":
            self._append(row, actor_person_id, "system", "Conversa marcada como resolvida.", now)
        elif changed_status == "open":
            self._append(row, actor_person_id, "system", "Conversa reaberta.", now)
        previews = self.conversations.last_message_bodies([row.id])
        names = self._names([row.assignee_person_id] if row.assignee_person_id else [])
        return self._out(row, names, previews.get(row.id))

    def delete(self, conversation_id: int) -> None:
        row = self._row(conversation_id)
        self.conversations.delete(row)

    # ------------------------------------------------------------------ internos

    def _row(self, conversation_id: int) -> Conversation:
        row = self.conversations.get(conversation_id)
        if row is None:
            raise AppError(404, "Atendimento não encontrado")
        return row

    def _append(
        self,
        row: Conversation,
        author_person_id: int,
        author_role: str,
        body: str,
        now: datetime,
    ) -> Message:
        message = self.conversations.add_message(
            conversation_id=row.id,
            author_person_id=author_person_id,
            author_role=author_role,
            body=body,
            now=now,
        )
        row.last_message_at = now
        row.updated_at = now
        self.conversations.save(row)
        return message

    @staticmethod
    def _author_role(row: Conversation, actor_person_id: int, actor_role: str) -> str:
        if row.requester_person_id == actor_person_id:
            return "requester"
        return "admin" if actor_role == "admin" else "agent"

    def _names(self, person_ids: list[int]) -> dict[int, str]:
        """Nomes vêm do autenticador. Falha ao consultar não derruba a tela."""
        ids = sorted({pid for pid in person_ids if pid})
        if not ids:
            return {}
        try:
            return {person.person_id: person.full_name for person in self.authenticator.lookup_names(ids)}
        except AppError:
            logger.warning("não foi possível resolver nomes no autenticador")
            return {}

    def _out(self, row: Conversation, names: dict[int, str], last_body: str | None) -> ConversationOut:
        return ConversationOut(
            id=row.id,
            requester_person_id=row.requester_person_id,
            requester_name=row.requester_name,
            company_label=row.company_label,
            status=row.status,
            assignee_person_id=row.assignee_person_id,
            assignee_name=names.get(row.assignee_person_id) if row.assignee_person_id else None,
            last_message_preview=_preview(last_body),
            created_at=row.created_at,
            updated_at=row.updated_at,
            last_message_at=row.last_message_at,
        )

    @staticmethod
    def _message_out(message: Message, names: dict[int, str]) -> MessageOut:
        return MessageOut(
            id=message.id,
            conversation_id=message.conversation_id,
            author_person_id=message.author_person_id,
            author_name=names.get(message.author_person_id),
            author_role=message.author_role,
            body=message.body,
            created_at=message.created_at,
        )

    def _detail(self, row: Conversation) -> ConversationDetailOut:
        messages = self.conversations.list_messages(row.id)
        ids = [message.author_person_id for message in messages]
        if row.assignee_person_id:
            ids.append(row.assignee_person_id)
        names = self._names(ids)
        last_body = messages[-1].body if messages else None
        base = self._out(row, names, last_body)
        return ConversationDetailOut(
            **base.model_dump(),
            messages=[self._message_out(message, names) for message in messages],
        )

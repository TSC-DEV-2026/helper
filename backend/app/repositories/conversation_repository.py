from datetime import datetime

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.models.conversation import Conversation
from app.models.message import Message


class ConversationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, conversation_id: int) -> Conversation | None:
        return self.db.query(Conversation).filter(Conversation.id == conversation_id).one_or_none()

    def list_page(
        self,
        *,
        status: str | None,
        assignee_person_id: int | None,
        requester_person_id: int | None,
        company_label: str | None,
        q: str | None,
        page: int,
        limit: int,
    ) -> tuple[list[Conversation], int]:
        query = self.db.query(Conversation)
        if status:
            query = query.filter(Conversation.status == status)
        if assignee_person_id is not None:
            query = query.filter(Conversation.assignee_person_id == assignee_person_id)
        if requester_person_id is not None:
            query = query.filter(Conversation.requester_person_id == requester_person_id)
        if company_label:
            query = query.filter(Conversation.company_label.ilike(f"%{company_label}%"))
        if q:
            pattern = f"%{q}%"
            message_match = (
                self.db.query(Message.id)
                .filter(Message.conversation_id == Conversation.id, Message.body.ilike(pattern))
                .exists()
            )
            clauses = [
                Conversation.requester_name.ilike(pattern),
                Conversation.company_label.ilike(pattern),
                message_match,
            ]
            if q.isdigit():
                clauses.append(Conversation.id == int(q))
            query = query.filter(or_(*clauses))
        total = query.count()
        items = (
            query.order_by(Conversation.last_message_at.desc(), Conversation.id.desc())
            .offset((page - 1) * limit)
            .limit(limit)
            .all()
        )
        return items, total

    def create(
        self,
        *,
        requester_person_id: int,
        requester_name: str | None,
        company_label: str | None,
        now: datetime,
    ) -> Conversation:
        row = Conversation(
            requester_person_id=requester_person_id,
            requester_name=requester_name,
            company_label=company_label,
            status="open",
            created_at=now,
            updated_at=now,
            last_message_at=now,
        )
        self.db.add(row)
        self.db.flush()
        return row

    def save(self, row: Conversation) -> Conversation:
        self.db.add(row)
        self.db.flush()
        return row

    def delete(self, row: Conversation) -> None:
        self.db.delete(row)
        self.db.flush()

    def add_message(
        self,
        *,
        conversation_id: int,
        author_person_id: int,
        author_role: str,
        body: str,
        now: datetime,
        attachment_key: str | None = None,
        attachment_name: str | None = None,
        attachment_content_type: str | None = None,
    ) -> Message:
        row = Message(
            conversation_id=conversation_id,
            author_person_id=author_person_id,
            author_role=author_role,
            body=body or "",
            attachment_key=attachment_key,
            attachment_name=attachment_name,
            attachment_content_type=attachment_content_type,
            created_at=now,
        )
        self.db.add(row)
        self.db.flush()
        return row

    def list_messages(self, conversation_id: int, *, after_id: int | None = None) -> list[Message]:
        query = self.db.query(Message).filter(Message.conversation_id == conversation_id)
        if after_id is not None and after_id > 0:
            query = query.filter(Message.id > after_id)
        return query.order_by(Message.created_at.asc(), Message.id.asc()).all()

    def last_message_bodies(self, conversation_ids: list[int]) -> dict[int, str]:
        """Preview da última mensagem (texto ou nome do anexo)."""
        if not conversation_ids:
            return {}
        latest = (
            self.db.query(func.max(Message.id))
            .filter(Message.conversation_id.in_(conversation_ids))
            .group_by(Message.conversation_id)
            .subquery()
        )
        rows = (
            self.db.query(Message.conversation_id, Message.body, Message.attachment_name)
            .filter(Message.id.in_(latest))
            .all()
        )
        out: dict[int, str] = {}
        for conv_id, body, attachment_name in rows:
            text = (body or "").strip()
            if text:
                out[int(conv_id)] = text
            elif attachment_name:
                out[int(conv_id)] = f"Anexo: {attachment_name}"
            else:
                out[int(conv_id)] = ""
        return out

from dataclasses import dataclass
from datetime import datetime

import pytest

from app.core.exceptions import AppError
from app.schemas.conversation import ConversationCreate, ConversationUpdate, MessageCreate
from app.services.conversation_service import ConversationService
from tests.fakes import FakeAuthenticator, FakeMembershipRepo


@dataclass
class Conv:
    id: int
    requester_person_id: int
    requester_name: str | None
    company_label: str | None
    status: str
    created_at: datetime
    updated_at: datetime
    last_message_at: datetime
    assignee_person_id: int | None = None


@dataclass
class Msg:
    id: int
    conversation_id: int
    author_person_id: int
    author_role: str
    body: str
    created_at: datetime
    attachment_key: str | None = None
    attachment_name: str | None = None
    attachment_content_type: str | None = None


class FakeConversationRepo:
    def __init__(self) -> None:
        self.convs: list[Conv] = []
        self.msgs: list[Msg] = []

    def get(self, conversation_id):
        return next((c for c in self.convs if c.id == conversation_id), None)

    def list_page(self, *, status, assignee_person_id, requester_person_id, company_label, q, page, limit):
        rows = [
            c
            for c in self.convs
            if (status is None or c.status == status)
            and (assignee_person_id is None or c.assignee_person_id == assignee_person_id)
            and (requester_person_id is None or c.requester_person_id == requester_person_id)
            and (not company_label or (c.company_label and company_label.lower() in c.company_label.lower()))
            and (
                not q
                or (c.requester_name and q.lower() in c.requester_name.lower())
                or (c.company_label and q.lower() in c.company_label.lower())
                or (q.isdigit() and c.id == int(q))
            )
        ]
        start = (page - 1) * limit
        return rows[start : start + limit], len(rows)

    def create(self, *, requester_person_id, requester_name, company_label, now):
        conv = Conv(
            id=len(self.convs) + 1,
            requester_person_id=requester_person_id,
            requester_name=requester_name,
            company_label=company_label,
            status="open",
            created_at=now,
            updated_at=now,
            last_message_at=now,
        )
        self.convs.append(conv)
        return conv

    def save(self, row):
        return row

    def delete(self, row):
        self.convs.remove(row)
        self.msgs = [m for m in self.msgs if m.conversation_id != row.id]

    def add_message(
        self,
        *,
        conversation_id,
        author_person_id,
        author_role,
        body,
        now,
        attachment_key=None,
        attachment_name=None,
        attachment_content_type=None,
    ):
        msg = Msg(
            len(self.msgs) + 1,
            conversation_id,
            author_person_id,
            author_role,
            body,
            now,
            attachment_key,
            attachment_name,
            attachment_content_type,
        )
        self.msgs.append(msg)
        return msg

    def list_messages(self, conversation_id, *, after_id=None):
        rows = [m for m in self.msgs if m.conversation_id == conversation_id]
        if after_id:
            rows = [m for m in rows if m.id > after_id]
        return rows

    def last_message_bodies(self, ids):
        out = {}
        for m in self.msgs:
            if m.conversation_id in ids:
                out[m.conversation_id] = m.body
        return out


def _service():
    auth = FakeAuthenticator()
    auth.add(1, "11111111111", "Admin Um")
    auth.add(2, "22222222222", "Agente Dois")
    auth.add(3, "33333333333", "Agente Inativo")
    members = FakeMembershipRepo()
    members.create(person_id=1, role="admin")
    members.create(person_id=2, role="agent")
    members.create(person_id=3, role="agent", active=False)
    return ConversationService(FakeConversationRepo(), members, auth)


def test_create_padrao_solicitante_e_quem_chama_com_primeira_mensagem():
    service = _service()
    out = service.create(1, "admin", ConversationCreate(first_message="Preciso de ajuda", company_label="ACME"))
    assert out.status == "open"
    assert out.requester_person_id == 1
    assert out.requester_name == "Admin Um"
    assert out.company_label == "ACME"
    assert [m.author_role for m in out.messages] == ["requester"]
    assert out.messages[0].author_name == "Admin Um"


def test_agente_responde_com_papel_agent_e_admin_com_papel_admin():
    service = _service()
    conv = service.create(1, "admin", ConversationCreate(requester_person_id=99, requester_name="Cliente"))
    by_agent = service.add_message(conv.id, 2, "agent", MessageCreate(body="Olá"))
    by_admin = service.add_message(conv.id, 1, "admin", MessageCreate(body="Oi"))
    assert by_agent.author_role == "agent"
    assert by_admin.author_role == "admin"


def test_fechar_gera_mensagem_de_sistema_e_bloqueia_reabrir():
    service = _service()
    conv = service.create(1, "admin", ConversationCreate(requester_person_id=99, first_message="x"))
    closed = service.update(conv.id, 2, ConversationUpdate(status="closed"))
    assert closed.status == "closed"
    assert service.get(conv.id).messages[-1].author_role == "system"
    with pytest.raises(AppError) as blocked:
        service.add_message(conv.id, 2, "agent", MessageCreate(body="mais uma"))
    assert blocked.value.status_code == 400
    with pytest.raises(AppError) as reopen:
        service.update(conv.id, 2, ConversationUpdate(status="open"))
    assert reopen.value.status_code == 400


def test_lista_filtra_status_padrao_open():
    service = _service()
    one = service.create(1, "admin", ConversationCreate(requester_person_id=99))
    two = service.create(1, "admin", ConversationCreate(requester_person_id=98))
    service.update(two.id, 1, ConversationUpdate(status="closed"))
    items, total = service.list(
        status="open",
        assignee_person_id=None,
        requester_person_id=None,
        company_label=None,
        q=None,
        page=1,
        limit=10,
    )
    assert [i.id for i in items] == [one.id] and total == 1
    _items, total_all = service.list(
        status="all",
        assignee_person_id=None,
        requester_person_id=None,
        company_label=None,
        q=None,
        page=1,
        limit=10,
    )
    assert total_all == 2
    with pytest.raises(AppError):
        service.list(
            status="foo",
            assignee_person_id=None,
            requester_person_id=None,
            company_label=None,
            q=None,
            page=1,
            limit=10,
        )


def test_atribuir_so_membro_ativo_e_null_remove():
    service = _service()
    conv = service.create(1, "admin", ConversationCreate(requester_person_id=99))
    with pytest.raises(AppError):
        service.update(conv.id, 1, ConversationUpdate(assignee_person_id=3))
    with pytest.raises(AppError):
        service.update(conv.id, 1, ConversationUpdate(assignee_person_id=77))
    assigned = service.update(conv.id, 1, ConversationUpdate(assignee_person_id=2))
    assert assigned.assignee_person_id == 2 and assigned.assignee_name == "Agente Dois"
    # omitir não altera
    kept = service.update(conv.id, 1, ConversationUpdate(status="open"))
    assert kept.assignee_person_id == 2
    cleared = service.update(conv.id, 1, ConversationUpdate.model_validate({"assignee_person_id": None}))
    assert cleared.assignee_person_id is None


def test_conversa_inexistente_404():
    service = _service()
    with pytest.raises(AppError) as exc:
        service.get(5)
    assert exc.value.status_code == 404

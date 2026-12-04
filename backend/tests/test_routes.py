"""Rotas de conversas e atendentes com services falsos (sem banco e sem Auther)."""

import pytest
from fastapi.testclient import TestClient

from app.api.dependencies.auth import Actor, require_admin, require_member
from app.api.dependencies.services import get_agent_service, get_conversation_service
from app.services.agent_service import AgentService
from app.services.conversation_service import ConversationService
from main import app
from tests.fakes import FakeAuthenticator, FakeMembershipRepo, FakeRevoker
from tests.test_conversation_service import FakeConversationRepo


@pytest.fixture()
def client():
    auth = FakeAuthenticator()
    auth.add(1, "11111111111", "Admin Um")
    auth.add(2, "22222222222", "Agente Dois")
    members = FakeMembershipRepo()
    members.create(person_id=1, role="admin")
    members.create(person_id=2, role="agent")
    conversations = ConversationService(FakeConversationRepo(), members, auth)
    agents = AgentService(members, auth, FakeRevoker(), FakeRevoker())

    actor = Actor(person_id=1, auth_version=1, sid="s", role="admin")
    app.dependency_overrides[require_member] = lambda: actor
    app.dependency_overrides[require_admin] = lambda: actor
    app.dependency_overrides[get_conversation_service] = lambda: conversations
    app.dependency_overrides[get_agent_service] = lambda: agents
    # Bearer ignora o CSRF; o token em si não é lido porque a dependency foi substituída.
    http = TestClient(app, headers={"Authorization": "Bearer teste"})
    yield http
    app.dependency_overrides.clear()


def test_fluxo_de_conversa(client):
    created = client.post(
        "/api/v1/conversations",
        json={"company_label": "ACME", "first_message": "Preciso de ajuda"},
    )
    assert created.status_code == 201
    body = created.json()
    assert body["error"] is None
    conv = body["data"]
    assert conv["status"] == "open" and conv["company_label"] == "ACME"
    assert conv["messages"][0]["body"] == "Preciso de ajuda"

    listed = client.get("/api/v1/conversations").json()["data"]
    assert listed["total"] == 1 and listed["page"] == 1
    assert listed["items"][0]["last_message_preview"] == "Preciso de ajuda"
    assert "messages" not in listed["items"][0]

    sent = client.post(f"/api/v1/conversations/{conv['id']}/messages", json={"body": "Olá!"})
    assert sent.status_code == 201
    assert sent.json()["data"]["author_name"] == "Admin Um"

    resolved = client.put(f"/api/v1/conversations/{conv['id']}", json={"status": "resolved"})
    assert resolved.json()["data"]["status"] == "resolved"
    assert client.get("/api/v1/conversations").json()["data"]["total"] == 0
    assert client.get("/api/v1/conversations?status=resolved").json()["data"]["total"] == 1

    detail = client.get(f"/api/v1/conversations/{conv['id']}?fields=id,status").json()["data"]
    assert detail == {"id": conv["id"], "status": "resolved"}

    assert client.get("/api/v1/conversations/999").status_code == 404
    assert client.get("/api/v1/conversations?status=xyz").status_code == 400


def test_mensagem_vazia_e_validacao(client):
    created = client.post("/api/v1/conversations", json={}).json()["data"]
    response = client.post(f"/api/v1/conversations/{created['id']}/messages", json={"body": ""})
    assert response.status_code == 400
    assert response.json()["error"]["message"] == "Dados inválidos"


def test_agentes(client):
    created = client.post(
        "/api/v1/agents",
        json={"cpf": "333.333.333-33", "full_name": "Carla", "email": "c@x.com"},
    )
    assert created.status_code == 201
    agent = created.json()["data"]
    assert agent["role"] == "agent" and agent["active"] is True

    listed = client.get("/api/v1/agents?limit=10").json()["data"]
    assert listed["total"] == 3

    off = client.put(f"/api/v1/agents/{agent['id']}", json={"active": False})
    assert off.json()["data"]["active"] is False

    last_admin = client.put("/api/v1/agents/1", json={"active": False})
    assert last_admin.status_code == 400

    deleted = client.delete(f"/api/v1/agents/{agent['id']}")
    assert deleted.status_code == 200 and deleted.json() == {"data": None, "error": None}

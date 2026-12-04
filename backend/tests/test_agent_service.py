import pytest

from app.core.exceptions import AppError
from app.schemas.agent import AgentCreate, AgentUpdate
from app.services.agent_service import AgentService
from tests.fakes import FakeAuthenticator, FakeMembershipRepo, FakeRevoker


def _service():
    auth = FakeAuthenticator()
    auth.add(1, "11111111111", "Admin Um")
    repo = FakeMembershipRepo()
    repo.create(person_id=1, role="admin")
    refreshes, sessions = FakeRevoker(), FakeRevoker()
    return AgentService(repo, auth, refreshes, sessions), auth, repo, refreshes, sessions


def test_create_chama_auther_sem_senha_e_grava_vinculo():
    service, auth, repo, _r, _s = _service()
    out = service.create(AgentCreate(cpf="222.222.222-22", full_name="Ana", email="ana@x.com"))
    assert out.role == "agent"
    assert out.active is True
    assert auth.upserts[-1]["password"] is None
    assert auth.upserts[-1]["cpf"] == "22222222222"
    assert repo.get_by_person(out.person_id) is not None


def test_create_pessoa_ja_atendente_recusa():
    service, _a, _r, _rf, _s = _service()
    with pytest.raises(AppError) as exc:
        service.create(AgentCreate(cpf="11111111111", full_name="Admin Um", email="a@x.com"))
    assert exc.value.status_code == 400


def test_nao_desativa_ultimo_admin():
    service, _a, repo, _rf, _s = _service()
    admin = repo.get_by_person(1)
    with pytest.raises(AppError):
        service.update(admin.id, AgentUpdate(active=False))
    with pytest.raises(AppError):
        service.update(admin.id, AgentUpdate(role="agent"))
    with pytest.raises(AppError):
        service.delete(admin.id)


def test_desativar_revoga_sessoes():
    service, _a, repo, refreshes, sessions = _service()
    out = service.create(AgentCreate(cpf="22222222222", full_name="Ana", email="ana@x.com"))
    updated = service.update(out.id, AgentUpdate(active=False))
    assert updated.active is False
    assert out.person_id in refreshes.revoked_all
    assert out.person_id in sessions.revoked_all


def test_com_dois_admins_pode_rebaixar_um():
    service, _a, repo, _rf, _s = _service()
    second = service.create(AgentCreate(cpf="33333333333", full_name="Bia", email="b@x.com", role="admin"))
    admin = repo.get_by_person(1)
    out = service.update(admin.id, AgentUpdate(role="agent"))
    assert out.role == "agent"
    assert second.role == "admin"


def test_get_inexistente_404():
    service, _a, _r, _rf, _s = _service()
    with pytest.raises(AppError) as exc:
        service.get(999)
    assert exc.value.status_code == 404

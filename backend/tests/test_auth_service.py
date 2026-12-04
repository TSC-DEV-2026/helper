from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from app.core.exceptions import AppError
from app.core.security import decode_access_token, hash_secret
from app.services.auth_service import AuthService
from tests.fakes import FakeAuthenticator, FakeMembershipRepo


class FakeRefreshRepo:
    def __init__(self) -> None:
        self.rows: dict[str, SimpleNamespace] = {}

    def save(self, *, person_id, token_hash, expires_at, auth_version, session_id=None):
        row = SimpleNamespace(
            person_id=person_id,
            token_hash=token_hash,
            expires_at=expires_at,
            auth_version=auth_version,
            session_id=session_id,
            revoked=False,
            revoked_at=None,
        )
        self.rows[token_hash] = row
        return row

    def get_by_hash(self, token_hash):
        return self.rows.get(token_hash)

    def revoke(self, row):
        row.revoked = True
        row.revoked_at = datetime.now(timezone.utc)

    def revoke_all(self, person_id):
        for row in self.rows.values():
            if row.person_id == person_id:
                self.revoke(row)

    def revoke_session(self, session_id):
        for row in self.rows.values():
            if row.session_id == session_id:
                self.revoke(row)

    def commit(self):
        pass


class FakeSessionRepo:
    def __init__(self) -> None:
        self.rows: dict[str, SimpleNamespace] = {}

    def create(self, *, sid, person_id, auth_version, client, label):
        row = SimpleNamespace(id=sid, person_id=person_id, revoked_at=None, client=client, label=label)
        self.rows[sid] = row
        return row

    def get(self, sid):
        return self.rows.get(sid)

    def revoke(self, row):
        row.revoked_at = datetime.now(timezone.utc)

    def revoke_all(self, person_id):
        for row in self.rows.values():
            if row.person_id == person_id:
                row.revoked_at = datetime.now(timezone.utc)


def _service():
    auth = FakeAuthenticator()
    auth.add(1, "11111111111", "Admin Um")
    auth.add(2, "22222222222", "Sem Vinculo")
    auth.add(3, "33333333333", "Inativo")
    members = FakeMembershipRepo()
    members.create(person_id=1, role="admin")
    members.create(person_id=3, role="agent", active=False)
    refreshes, sessions = FakeRefreshRepo(), FakeSessionRepo()
    return AuthService(members, refreshes, sessions, auth), refreshes, sessions


def test_login_com_vinculo_ativo_emite_access_sem_tenant():
    service, refreshes, sessions = _service()
    issued = service.login("111.111.111-11", "senha-forte-1")
    payload = decode_access_token(issued.access_token)
    assert payload["sub"] == 1
    assert "tenant_id" not in payload
    assert payload["sid"] == issued.sid
    assert issued.view.role == "admin"
    assert hash_secret(issued.refresh_token) in refreshes.rows
    assert issued.sid in sessions.rows


def test_login_sem_vinculo_403():
    service, _r, _s = _service()
    with pytest.raises(AppError) as exc:
        service.login("22222222222", "senha-forte-1")
    assert exc.value.status_code == 403


def test_login_vinculo_inativo_403():
    service, _r, _s = _service()
    with pytest.raises(AppError) as exc:
        service.login("33333333333", "senha-forte-1")
    assert exc.value.status_code == 403


def test_login_senha_errada_401():
    service, _r, _s = _service()
    with pytest.raises(AppError) as exc:
        service.login("11111111111", "errada")
    assert exc.value.status_code == 401


def test_refresh_rotaciona_e_reuso_revoga_familia():
    service, refreshes, _s = _service()
    first = service.login("11111111111", "senha-forte-1")
    second = service.refresh(first.refresh_token)
    assert second.sid == first.sid
    # O refresh antigo foi revogado; reapresentar dentro da folga é 401 sem derrubar a sessão nova.
    with pytest.raises(AppError) as exc:
        service.refresh(first.refresh_token)
    assert exc.value.status_code == 401
    assert refreshes.rows[hash_secret(second.refresh_token)].revoked is False


def test_refresh_com_auth_version_diferente_401():
    service, refreshes, _s = _service()
    issued = service.login("11111111111", "senha-forte-1")
    service.authenticator.people[1].auth_version = 2
    with pytest.raises(AppError) as exc:
        service.refresh(issued.refresh_token)
    assert exc.value.status_code == 401
    assert refreshes.rows[hash_secret(issued.refresh_token)].revoked is True


def test_logout_revoga_so_a_sessao():
    service, refreshes, sessions = _service()
    one = service.login("11111111111", "senha-forte-1")
    two = service.login("11111111111", "senha-forte-1")
    service.logout(1, sid=one.sid)
    assert sessions.rows[one.sid].revoked_at is not None
    assert sessions.rows[two.sid].revoked_at is None
    assert refreshes.rows[hash_secret(two.refresh_token)].revoked is False

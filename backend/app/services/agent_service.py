from __future__ import annotations

import logging

from app.core.config import settings
from app.core.cpf import normalize_cpf, normalize_email
from app.core.exceptions import AppError
from app.core.session_guard import forget_auth_version
from app.models.membership import Membership
from app.repositories.membership_repository import MembershipRepository
from app.repositories.refresh_token_repository import RefreshTokenRepository
from app.repositories.session_repository import SessionRepository
from app.schemas.agent import AgentCreate, AgentOut, AgentUpdate
from app.services.authenticator_client import AuthenticatorClient

logger = logging.getLogger("helper.agents")

ROLES = {"admin", "agent"}
LAST_ADMIN = "O Helper precisa de pelo menos um administrador ativo."


class AgentService:
    def __init__(
        self,
        memberships: MembershipRepository,
        authenticator: AuthenticatorClient,
        refreshes: RefreshTokenRepository | None = None,
        sessions: SessionRepository | None = None,
    ) -> None:
        self.memberships = memberships
        self.authenticator = authenticator
        self.refreshes = refreshes
        self.sessions = sessions

    def list(
        self,
        *,
        role: str | None,
        active: bool | None,
        person_id: int | None,
        page: int,
        limit: int,
    ) -> tuple[list[AgentOut], int]:
        if role is not None:
            role = self._role(role)
        rows, total = self.memberships.list_page(
            role=role,
            active=active,
            person_id=person_id,
            page=page,
            limit=limit,
        )
        names = {
            person.person_id: person.full_name
            for person in self.authenticator.lookup_names([row.person_id for row in rows])
        }
        return [self._out(row, names.get(row.person_id, "")) for row in rows], total

    def get(self, membership_id: int) -> AgentOut:
        row = self._row(membership_id)
        return self._out_with_name(row)

    def create(self, data: AgentCreate) -> AgentOut:
        role = self._role(data.role)
        person_id, _created = self.authenticator.upsert_person(
            cpf=normalize_cpf(data.cpf),
            email=normalize_email(str(data.email)),
            full_name=data.full_name.strip(),
            password=None,
            redirect_url=settings.PUBLIC_APP_URL,
        )
        if self.memberships.get_by_person(person_id) is not None:
            raise AppError(400, "Esta pessoa já é atendente")
        row = self.memberships.create(person_id=person_id, role=role)
        logger.info("atendente criado person_id=%s role=%s", person_id, role)
        return self._out_with_name(row)

    def update(self, membership_id: int, data: AgentUpdate) -> AgentOut:
        row = self._row(membership_id)
        new_role = self._role(data.role) if data.role is not None else row.role
        new_active = data.active if data.active is not None else bool(row.active)
        was_admin = row.role == "admin" and bool(row.active)
        will_be_admin = new_role == "admin" and new_active
        if was_admin and not will_be_admin and self.memberships.count_active_admins() <= 1:
            raise AppError(400, LAST_ADMIN)
        deactivated = bool(row.active) and not new_active
        row.role = new_role
        row.active = new_active
        self.memberships.save(row)
        if deactivated:
            self._revoke_sessions(row.person_id)
        return self._out_with_name(row)

    def delete(self, membership_id: int) -> None:
        row = self._row(membership_id)
        if row.role == "admin" and bool(row.active) and self.memberships.count_active_admins() <= 1:
            raise AppError(400, LAST_ADMIN)
        person_id = row.person_id
        self.memberships.delete(row)
        self._revoke_sessions(person_id)

    def _row(self, membership_id: int) -> Membership:
        row = self.memberships.get(membership_id)
        if row is None:
            raise AppError(404, "Atendente não encontrado")
        return row

    def _revoke_sessions(self, person_id: int) -> None:
        forget_auth_version(person_id)
        if self.refreshes is not None:
            self.refreshes.revoke_all(person_id)
        if self.sessions is not None:
            self.sessions.revoke_all(person_id)

    def _out_with_name(self, row: Membership) -> AgentOut:
        person = self.authenticator.person_state(row.person_id)
        return self._out(row, person.full_name)

    @staticmethod
    def _out(row: Membership, full_name: str) -> AgentOut:
        return AgentOut(
            id=row.id,
            person_id=row.person_id,
            full_name=full_name,
            role=row.role,
            active=bool(row.active),
            created_at=row.created_at,
        )

    @staticmethod
    def _role(value: str) -> str:
        role = value.strip().lower()
        if role not in ROLES:
            raise AppError(400, "Papel inválido")
        return role

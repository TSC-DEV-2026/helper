import logging
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from app.core.auth_events import log_auth_version_bump, log_refresh_reuse, log_sid_revoked
from app.core.config import settings
from app.core.cpf import normalize_cpf, normalize_email
from app.core.exceptions import AppError
from app.core.security import (
    JWTError,
    REUSE_GRACE_SECONDS,
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
    hash_secret,
    new_secret,
    new_sid,
    utcnow,
    validate_password,
)
from app.core.session_guard import forget_auth_version
from app.repositories.membership_repository import MembershipRepository
from app.repositories.refresh_token_repository import RefreshTokenRepository
from app.repositories.session_repository import SessionRepository
from app.schemas.auth import SessionOut
from app.services.authenticator_client import AuthenticatorClient, RemotePerson

logger = logging.getLogger("helper.auth")

NO_ACCESS = "Sem acesso ao Helper"


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


@dataclass
class IssuedSession:
    access_token: str
    refresh_token: str
    csrf_token: str
    view: SessionOut
    sid: str


class AuthService:
    def __init__(
        self,
        memberships: MembershipRepository,
        refreshes: RefreshTokenRepository,
        sessions: SessionRepository,
        authenticator: AuthenticatorClient,
    ) -> None:
        self.memberships = memberships
        self.refreshes = refreshes
        self.sessions = sessions
        self.authenticator = authenticator

    def login(self, cpf: str, password: str, *, label: str | None = None) -> IssuedSession:
        person = self.authenticator.verify(normalize_cpf(cpf), password)
        membership = self.memberships.get_by_person(person.person_id)
        if membership is None or not membership.active:
            logger.info("login sem vínculo ativo person_id=%s", person.person_id)
            raise AppError(403, NO_ACCESS)
        logger.info("login aceito person_id=%s", person.person_id)
        return self._issue(person, membership.role, label=label)

    def refresh(self, raw_refresh: str, *, label: str | None = None) -> IssuedSession:
        try:
            payload = decode_refresh_token(raw_refresh)
            person_id = int(payload["sub"])
            token_version = int(payload["auth_version"])
            sid = str(payload.get("sid") or "")
        except (JWTError, KeyError, TypeError, ValueError):
            raise AppError(401, "Não autenticado") from None
        row = self.refreshes.get_by_hash(hash_secret(raw_refresh))
        if row is not None and row.revoked:
            self._reject_reused(row, sid=sid or getattr(row, "session_id", None))
        if (
            row is None
            or row.expires_at <= utcnow()
            or row.person_id != person_id
            or row.auth_version != token_version
        ):
            raise AppError(401, "Não autenticado")
        if sid:
            session = self.sessions.get(sid)
            if session is None or session.revoked_at is not None:
                self.refreshes.revoke(row)
                raise AppError(401, "Não autenticado")
        try:
            person = self.authenticator.person_state(person_id)
        except AppError as exc:
            self.refreshes.revoke(row)
            if exc.status_code == 404:
                raise AppError(401, "Não autenticado") from None
            raise
        if not person.is_active or person.auth_version != row.auth_version:
            self.refreshes.revoke(row)
            logger.info("refresh revogado person_id=%s", person_id)
            raise AppError(401, "Não autenticado")
        membership = self.memberships.get_by_person(person_id)
        if membership is None or not membership.active:
            self.refreshes.revoke(row)
            raise AppError(403, NO_ACCESS)
        self.refreshes.revoke(row)
        return self._issue(person, membership.role, label=label, sid=sid or None)

    def logout(self, person_id: int, sid: str | None = None) -> None:
        if sid:
            row = self.sessions.get(sid)
            if row is not None and row.person_id == person_id:
                self.sessions.revoke(row)
                self.refreshes.revoke_session(sid)
                log_sid_revoked(person_id=person_id, sid=sid, reason="logout")
                logger.info("logout person_id=%s sid=%s", person_id, sid)
                return
        self.logout_all(person_id)

    def logout_all(self, person_id: int) -> None:
        forget_auth_version(person_id)
        self.refreshes.revoke_all(person_id)
        self.sessions.revoke_all(person_id)
        log_auth_version_bump(person_id=person_id, reason="logout_all")
        logger.info("logout_all person_id=%s", person_id)

    def forgot(self, email: str) -> None:
        self.authenticator.forgot_password(normalize_email(email), settings.PUBLIC_APP_URL)

    def reset_password(self, token: str, new_password: str) -> None:
        validate_password(new_password)
        self.authenticator.reset_password(token, new_password)

    def change_password(self, person_id: int, current_password: str, new_password: str) -> None:
        validate_password(new_password)
        self.authenticator.change_password(person_id, current_password, new_password)
        forget_auth_version(person_id)
        self.refreshes.revoke_all(person_id)
        self.sessions.revoke_all(person_id)
        log_auth_version_bump(person_id=person_id, reason="change_password")
        logger.info("change_password person_id=%s", person_id)

    def session_view(self, person_id: int) -> SessionOut:
        person = self.authenticator.person_state(person_id)
        if not person.is_active:
            raise AppError(403, "Pessoa inativa")
        membership = self.memberships.get_by_person(person_id)
        if membership is None or not membership.active:
            raise AppError(403, NO_ACCESS)
        return self._view(person, membership.role)

    def _reject_reused(self, row, *, sid: str | None = None) -> None:
        revoked_at = getattr(row, "revoked_at", None)
        if revoked_at is not None and utcnow() - _as_utc(revoked_at) < timedelta(seconds=REUSE_GRACE_SECONDS):
            raise AppError(401, "Não autenticado")
        log_refresh_reuse(person_id=row.person_id, sid=sid or getattr(row, "session_id", None))
        self.refreshes.revoke_all(row.person_id)
        self.sessions.revoke_all(row.person_id)
        commit = getattr(self.refreshes, "commit", None)
        if callable(commit):
            commit()
        raise AppError(401, "Não autenticado")

    def _issue(
        self,
        person: RemotePerson,
        role: str,
        *,
        label: str | None = None,
        sid: str | None = None,
    ) -> IssuedSession:
        sid = sid or new_sid()
        existing = self.sessions.get(sid)
        if existing is None:
            self.sessions.create(
                sid=sid,
                person_id=person.person_id,
                auth_version=person.auth_version,
                client="web",
                label=label,
            )
        elif existing.revoked_at is not None:
            sid = new_sid()
            self.sessions.create(
                sid=sid,
                person_id=person.person_id,
                auth_version=person.auth_version,
                client="web",
                label=label,
            )
        access = create_access_token(person.person_id, person.auth_version, sid)
        raw_refresh, expires_at = create_refresh_token(person.person_id, person.auth_version, sid)
        self.refreshes.save(
            person_id=person.person_id,
            token_hash=hash_secret(raw_refresh),
            expires_at=expires_at,
            auth_version=person.auth_version,
            session_id=sid,
        )
        return IssuedSession(
            access_token=access,
            refresh_token=raw_refresh,
            csrf_token=new_secret(),
            view=self._view(person, role),
            sid=sid,
        )

    @staticmethod
    def _view(person: RemotePerson, role: str) -> SessionOut:
        return SessionOut(
            person_id=person.person_id,
            full_name=person.full_name,
            email=person.email,
            cpf=person.cpf,
            role=role,
        )

from dataclasses import dataclass

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.api.dependencies.database import get_db
from app.core.exceptions import AppError
from app.core.security import JWTError, access_cookie, decode_access_token
from app.core.session_guard import assert_access_current
from app.repositories.membership_repository import MembershipRepository


@dataclass
class Actor:
    person_id: int
    auth_version: int
    sid: str | None = None
    role: str | None = None


def read_access_token(request: Request) -> str | None:
    header = request.headers.get("authorization", "")
    if header.lower().startswith("bearer "):
        token = header[7:].strip()
        return token or None
    return request.cookies.get(access_cookie())


def get_actor(request: Request) -> Actor:
    token = read_access_token(request)
    if not token:
        raise AppError(401, "Não autenticado")
    try:
        payload = decode_access_token(token)
        person_id = int(payload["sub"])
        token_version = int(payload["auth_version"])
        sid = str(payload["sid"]) if payload.get("sid") else None
    except (JWTError, KeyError, TypeError, ValueError):
        raise AppError(401, "Não autenticado") from None
    assert_access_current(person_id, token_version, sid=sid)
    request.state.sid = sid
    return Actor(person_id=person_id, auth_version=token_version, sid=sid)


def optional_actor(request: Request) -> Actor | None:
    if read_access_token(request) is None:
        return None
    try:
        return get_actor(request)
    except AppError:
        return None


def require_member(request: Request, db: Session = Depends(get_db)) -> Actor:
    """Pessoa autenticada com vínculo local ativo (admin ou agent)."""
    actor = get_actor(request)
    membership = MembershipRepository(db).get_by_person(actor.person_id)
    if membership is None or not membership.active:
        raise AppError(403, "Sem acesso ao Helper")
    actor.role = membership.role
    return actor


def require_admin(actor: Actor = Depends(require_member)) -> Actor:
    if actor.role != "admin":
        raise AppError(403, "Sem permissão")
    return actor

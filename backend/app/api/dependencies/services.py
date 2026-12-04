from fastapi import Depends
from sqlalchemy.orm import Session

from app.api.dependencies.database import get_db
from app.repositories.conversation_repository import ConversationRepository
from app.repositories.membership_repository import MembershipRepository
from app.repositories.refresh_token_repository import RefreshTokenRepository
from app.repositories.session_repository import SessionRepository
from app.services.agent_service import AgentService
from app.services.auth_service import AuthService
from app.services.authenticator_client import AuthenticatorClient
from app.services.conversation_service import ConversationService


def get_authenticator() -> AuthenticatorClient:
    return AuthenticatorClient()


def get_auth_service(
    db: Session = Depends(get_db),
    authenticator: AuthenticatorClient = Depends(get_authenticator),
) -> AuthService:
    return AuthService(
        MembershipRepository(db),
        RefreshTokenRepository(db),
        SessionRepository(db),
        authenticator,
    )


def get_agent_service(
    db: Session = Depends(get_db),
    authenticator: AuthenticatorClient = Depends(get_authenticator),
) -> AgentService:
    return AgentService(
        MembershipRepository(db),
        authenticator,
        RefreshTokenRepository(db),
        SessionRepository(db),
    )


def get_conversation_service(
    db: Session = Depends(get_db),
    authenticator: AuthenticatorClient = Depends(get_authenticator),
) -> ConversationService:
    return ConversationService(
        ConversationRepository(db),
        MembershipRepository(db),
        authenticator,
    )

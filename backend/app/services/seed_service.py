import logging

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.cpf import normalize_cpf
from app.repositories.membership_repository import MembershipRepository
from app.services.authenticator_client import AuthenticatorClient

logger = logging.getLogger("helper.seed")


def seed_admin(db: Session) -> None:
    """Garante a pessoa do primeiro admin no Auther e o vínculo admin local."""
    if not all(
        (
            settings.SEED_ADMIN_CPF.strip(),
            settings.SEED_ADMIN_EMAIL.strip(),
            settings.SEED_ADMIN_FULL_NAME.strip(),
        )
    ):
        return
    password = settings.SEED_ADMIN_PASSWORD.strip() or None
    try:
        person_id, _created = AuthenticatorClient().upsert_person(
            cpf=normalize_cpf(settings.SEED_ADMIN_CPF),
            email=settings.SEED_ADMIN_EMAIL.strip().lower(),
            full_name=settings.SEED_ADMIN_FULL_NAME.strip(),
            password=password,
            redirect_url=settings.PUBLIC_APP_URL,
        )
        memberships = MembershipRepository(db)
        if memberships.get_by_person(person_id) is not None:
            return
        memberships.create(person_id=person_id, role="admin")
        db.commit()
        logger.info("admin inicial criado person_id=%s", person_id)
    except Exception:
        db.rollback()
        logger.exception("seed do admin inicial não aplicado")

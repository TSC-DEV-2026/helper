from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.membership import Membership


class MembershipRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, membership_id: int) -> Membership | None:
        return self.db.query(Membership).filter(Membership.id == membership_id).one_or_none()

    def get_by_person(self, person_id: int) -> Membership | None:
        return self.db.query(Membership).filter(Membership.person_id == person_id).one_or_none()

    def list_page(
        self,
        *,
        role: str | None,
        active: bool | None,
        person_id: int | None,
        page: int,
        limit: int,
    ) -> tuple[list[Membership], int]:
        query = self.db.query(Membership)
        if role:
            query = query.filter(Membership.role == role)
        if active is not None:
            query = query.filter(Membership.active.is_(active))
        if person_id is not None:
            query = query.filter(Membership.person_id == person_id)
        total = query.count()
        items = query.order_by(Membership.id.asc()).offset((page - 1) * limit).limit(limit).all()
        return items, total

    def create(self, *, person_id: int, role: str, active: bool = True) -> Membership:
        row = Membership(person_id=person_id, role=role, active=active, created_at=datetime.now(timezone.utc))
        self.db.add(row)
        self.db.flush()
        return row

    def save(self, row: Membership) -> Membership:
        self.db.add(row)
        self.db.flush()
        return row

    def delete(self, row: Membership) -> None:
        self.db.delete(row)
        self.db.flush()

    def count_active_admins(self) -> int:
        return (
            self.db.query(Membership)
            .filter(Membership.role == "admin", Membership.active.is_(True))
            .count()
        )

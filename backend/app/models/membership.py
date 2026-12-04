from sqlalchemy import BigInteger, Boolean, Column, DateTime, String, func

from app.db.base import Base


class Membership(Base):
    __tablename__ = "memberships"

    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    person_id = Column(BigInteger, nullable=False, unique=True, index=True)
    role = Column(String(16), nullable=False)
    active = Column(Boolean, nullable=False, default=True, server_default="true")
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

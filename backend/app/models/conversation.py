from sqlalchemy import BigInteger, Column, DateTime, String, func

from app.db.base import Base


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    requester_person_id = Column(BigInteger, nullable=False, index=True)
    requester_name = Column(String(255), nullable=True)
    company_label = Column(String(255), nullable=True)
    status = Column(String(16), nullable=False, default="open", server_default="open", index=True)
    assignee_person_id = Column(BigInteger, nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    last_message_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), index=True)

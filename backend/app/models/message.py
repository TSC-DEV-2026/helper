from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, String, Text, func

from app.db.base import Base


class Message(Base):
    __tablename__ = "messages"

    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    conversation_id = Column(
        BigInteger,
        ForeignKey("conversations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    author_person_id = Column(BigInteger, nullable=False, index=True)
    author_role = Column(String(16), nullable=False)
    body = Column(Text, nullable=False, default="", server_default="")
    attachment_key = Column(String(512), nullable=True)
    attachment_name = Column(String(255), nullable=True)
    attachment_content_type = Column(String(128), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

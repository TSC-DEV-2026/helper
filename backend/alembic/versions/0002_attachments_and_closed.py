"""attachments on messages; closed status supported in app layer

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-04
"""
from alembic import op
import sqlalchemy as sa

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("messages", sa.Column("attachment_key", sa.String(512), nullable=True))
    op.add_column("messages", sa.Column("attachment_name", sa.String(255), nullable=True))
    op.add_column("messages", sa.Column("attachment_content_type", sa.String(128), nullable=True))
    op.alter_column("messages", "body", existing_type=sa.Text(), server_default="")


def downgrade() -> None:
    op.alter_column("messages", "body", existing_type=sa.Text(), server_default=None)
    op.drop_column("messages", "attachment_content_type")
    op.drop_column("messages", "attachment_name")
    op.drop_column("messages", "attachment_key")

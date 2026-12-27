"""create notes

Revision ID: 1436cec8c435
Revises: 
Create Date: 2026-12-03 22:02:42.669750

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '1436cec8c435'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "notes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("titre", sa.String(length=200), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("notes")

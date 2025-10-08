"""add content column to post table

Revision ID: ee02db16ee99
Revises: 8711813ba14d
Create Date: 2025-09-25 15:54:52.138958

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ee02db16ee99'
down_revision: Union[str, Sequence[str], None] = '8711813ba14d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('posts', sa.Column('content', sa.String(), nullable=False))
    pass


def downgrade() -> None:
    op.drop_column('posts', 'content')
    pass

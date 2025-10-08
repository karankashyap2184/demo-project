"""add foreign-key to post table

Revision ID: d23d9f9a1d3f
Revises: 30ca265f51fe
Create Date: 2025-09-25 16:23:41.514199

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd23d9f9a1d3f'
down_revision: Union[str, Sequence[str], None] = '30ca265f51fe'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('posts', sa.Column('owner_id', sa.Integer(), nullable=False))
    op.create_foreign_key('posts_owned_users_fk', source_table='posts', referent_table='users', local_cols=['owner_id'], remote_cols=['id'], ondelete='CASCADE')
    pass


def downgrade() -> None:
    op.drop_constraint('posts_owned_users_fk', table_name='posts')
    op.drop_column('posts', 'owner_id')
    pass

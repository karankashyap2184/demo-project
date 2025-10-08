"""merge heads

Revision ID: 063ec0afde30
Revises: 4d10431fd147, d3f80baa3c40
Create Date: 2025-10-06 16:10:19.297472

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '063ec0afde30'
down_revision: Union[str, Sequence[str], None] = ('4d10431fd147', 'd3f80baa3c40')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass

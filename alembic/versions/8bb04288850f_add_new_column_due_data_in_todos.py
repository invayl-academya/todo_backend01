"""add new column due_data in Todos

Revision ID: 8bb04288850f
Revises: 59580a3a464d
Create Date: 2025-10-02 10:45:22.878027

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8bb04288850f'
down_revision: Union[str, Sequence[str], None] = '59580a3a464d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column("todos" ,sa.Column("due_date" , sa.DateTime(), nullable=True))
    # pass


def downgrade() -> None:
    """Downgrade schema."""
    pass

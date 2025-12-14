"""create tables

Revision ID: 0cd987e7d1ec
Revises:
Create Date: 2025-12-14 01:03:02.463219

"""

from typing import Sequence, Union

# revision identifiers, used by Alembic.
revision: str = "0cd987e7d1ec"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
